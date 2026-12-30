"""bone_archer: tall, thin, upright, proud; a violet hood in tatters, a bow of one great rib with a string of light. Somebody's arrow has been through his skull for years."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
OUT = args()[0]
m = Man(S=1.10, leg=1.10, torso=.94, arm=1.08, shoulder=1.02, neck=1.15, head=1.32, thick=.80, hand=1.42)
J, S = m.J, m.S; H = J['Head'] + V(0, -.02, .0); Z = lambda x, y, z: H + V(x, y, z); BO, VI, PL, LI = '#f7dfae', '#8a4ad8', '#4a2f86', '#d9a8ff'
m.bone('jaw', 'Head', Z(0, .0, .045), Z(0, -.12, -.02), .03); m.bone('tip', 'Head', Z(0, .17, .20), Z(0, .36, .06), .04); m.bone('cape1', 'Spine2', J['Spine2'] + V(0, .13, .10), J['Spine2'] + V(0, .20, -.30), .08); m.bone('cape2', 'cape1', J['Spine2'] + V(0, .20, -.30), J['Spine2'] + V(0, .25, -.78), .08)
LH = J['LeftHand']; big = m.S * m.big; GR = LH + np.array([.092, -.016, -.033]) * big; STR = .24; m.bone('nock', 'LeftHand', GR + V(-STR, 0, 0), GR + V(-STR + .05, 0, 0), .01); m.bone('arrow', 'Spine2', J['Spine2'] + V(-.10, .20, .05), J['Spine2'] + V(-.10, .20, -.20), .01)
bones = []; A = lambda *q: bones.append(q); C0 = lerp(J['Spine1'], J['Spine2'], .60)
for q in backbone(m, .027, BO, n=11, y=.030, bulge=.0): A(*q)
for q in ribs(m, C0, .150, .120, .34, 5, .0135, BO, lean=.34): A(*q)
f = Field(J['Hips'] - .24, J['Hips'] + .24, .012); [f.chain([J['Hips'] + V(.025 * x, .05, .02), J['Hips'] + V(.125 * x, .02, .085), J['Hips'] + V(.13 * x, -.045, .01), J['Hips'] + V(.025 * x, -.065, -.07)], [.036, .034, .032, .024], .025) for x in (1, -1)]; A(blob(f, 280, BO), 'Hips')
for s, x in (('Left', 1), ('Right', -1)):
    A(longbone(J['Spine2'] + V(.02 * x, -.07, .12), J[s + 'Arm'] + V(-.01 * x, -.01, .03), .016, BO, 70), s + 'Shoulder'); A(longbone(J[s + 'Arm'] + V(.01 * x, 0, 0), J[s + 'ForeArm'] - V(.02 * x, 0, 0), .023, BO, 120), s + 'Arm'); a, b = J[s + 'ForeArm'] + V(.02 * x, 0, 0), J[s + 'Hand'] - V(.01 * x, 0, 0); A(longbone(a + V(0, -.011, .005), b + V(0, -.015, 0), .016, BO, 90), s + 'ForeArm'); A(longbone(a + V(0, .017, -.004), b + V(0, .015, 0), .012, BO, 70), s + 'ForeArm')
    A(longbone(J[s + 'UpLeg'] + V(.015 * x, 0, 0), J[s + 'Leg'] + V(0, 0, .025), .029, BO, 130), s + 'UpLeg'); A(ball(J[s + 'Leg'] + V(0, -.03, 0), (.034, .024, .038), BO, 7, 5), s + 'Leg'); a, b = J[s + 'Leg'] - V(0, 0, .03), J[s + 'Foot'] + V(0, 0, .02); A(longbone(a, b, .023, BO, 110), s + 'Leg')
    h = m.hand(s, BO, True, 4, 1.0, None, 400); A(h, s + 'Hand')
# boots with turned-down tops and long toes, far too large for the shins in them
for s, x in (('Left', 1), ('Right', -1)):
    O = J[s + 'Foot']; f = Field(O - V(.16, .42, O[2] + .02), O + V(.16, .18, .30), .012); f.limb(O + V(0, .01, .20), O + V(0, .015, -.01), .070, .062, .02); f.ell(O + V(0, .03, -O[2] + .05), (.062, .078, .055), .04); f.chain([O + V(0, -.05, -O[2] + .05), O + V(.01 * x, -.17, -O[2] + .046), O + V(.015 * x, -.28, -O[2] + .06), O + V(.02 * x, -.33, -O[2] + .125)], [.060, .054, .032, .012], .03); f.halve(2, 0, 1); bt = blob(f, 380, PL, 1); dye(bt, VI, ss(.1, .9, bt.normals()[:, 2]) * .5); cuff = at(turn([(.072, -.045), (.108, -.02), (.100, .015), (.070, .02)], 11, VI, bump=lambda A_, z: .10 * np.sin(A_ * 5 + x)), O + V(0, .01, .20)); buck = at(metal(box((.05, .02, .045), .006), 'gold'), O + V(0, -.068, .06)); w = m.weigh(bt.p, [s + 'Foot', s + 'ToeBase'], .012); bones += [(bt, w), (cuff, s + 'Foot'), (buck, s + 'Foot')]
# the skull in its hood
f = Field(H - V(.22, .24, .20), H + V(.22, .24, .34), .0100); f.ell(Z(0, .02, .160), (.120, .140, .128)); f.ell(Z(0, -.085, .070), (.074, .062, .070), .045); [f.ell(Z(.072 * x, -.080, .085), (.028, .036, .020), .02) for x in (1, -1)]; [f.limb(Z(.012 * x, -.145, .150), Z(.095 * x, -.100, .190), .020, .015, .02) for x in (1, -1)]
[f.ell(Z(.050 * x, -.135, .125), (.037, .05, .034), .010, cut=True, R=R(0, 22 * x, 0)) for x in (1, -1)]; f.limb(Z(0, -.16, .055), Z(0, -.16, .088), .014, .006, .006, cut=True); f.halve(2, H[2] + .022, 1); sk = blob(f, 800, BO); q = sk.p - H; dye(sk, '#3a1f6a', np.maximum(*[np.exp(-(((q[:, 0] - .050 * x) / .034) ** 2 + ((q[:, 2] - .125) / .032) ** 2) ** 2) for x in (1, -1)]) * ss(-.13, -.10, q[:, 1]) * 1.0); dye(sk, '#3a1f6a', ((np.abs(q[:, 0]) < .013) & (np.abs(q[:, 2] - .072) < .02) & (q[:, 1] < -.10)) * .9)
eyes = [(glow(ball(Z(.050 * x, -.112, .122), (.021, .016, .021), '#ff4fe8', 8, 6), None, .22), 'Head') for x in (1, -1)]; teeth = [(at(box((.018, .016, .026), .004, '#fff6dc'), Z(x, -.128 + 4 * abs(x) ** 1.5 * .5, .018), (0, 0, x * 500)), 'Head') for x in (-.040, -.020, 0, .020, .040)]
f = Field(H - V(.18, .22, .14), H + V(.18, .12, .12), .010); f.chain([Z(.078, .0, .060), Z(.070, -.03, -.005), Z(.036, -.112, -.036), Z(-.036, -.112, -.036), Z(-.070, -.03, -.005), Z(-.078, .0, .060)], [.014, .020, .023, .023, .020, .014], .012); jaw = blob(f, 260, BO)
f = Field(H - V(.36, .36, .36), H + V(.36, .60, .46), .0135); f.ell(Z(0, .045, .165), (.172, .175, .185)); f.chain([Z(0, .12, .24), Z(0, .24, .22), Z(.01, .36, .08), Z(.03, .42, -.06)], [.115, .080, .050, .018], .06); f.ell(Z(0, .03, -.05), (.20, .17, .10), .06); f.ell(Z(0, -.17, .105), (.118, .19, .160), .02, cut=True); f.ell(Z(0, .0, .12), (.140, .150, .150), .01, cut=True); f.limb(Z(0, -.1, .30), Z(0, .02, .345), .06, .04, .05); f.ell(Z(0, -.17, .105), (.112, .17, .150), .02, cut=True); f.ell(Z(.155, .10, .22), (.05, .035, .06), .005, cut=True); f.ell(Z(-.06, .26, .16), (.03, .05, .03), .005, cut=True)
hood = crisp(blob(f, 1250, VI, 1), 55); q = hood.p - H; dye(hood, PL, ss(.02, -.10, q[:, 2]) * .7); dye(hood, '#2a1a5a', ss(.10, -.02, (np.hypot(q[:, 0] / .118, (q[:, 2] - .105) / .160) - .95)) * ss(.10, .0, q[:, 1]) * 1.0 * (np.einsum('ij,ij->i', hood.normals(), hood.p - Z(0, .04, .12)) < 0)); dye(hood, LI, ss(.012, .0, np.abs(np.hypot(q[:, 0] / .118, (q[:, 2] - .105) / .160) - 1.05) * .12) * ss(-.02, -.06, q[:, 1]) * .9)
# the arrow that hit him once
d = unit(V(1, .25, .28)); M = aim(d); thru = at(fuse([pipe([(0, 0, -.30), (0, 0, .27)], .0115, 6, 2, 'palewood'), at(crisp(turn([(.0, .10), (.030, .0), (.0, -.02)], 4, 'steel'), 20), (0, 0, .27)), *[at(slab([(0, 0), (.055, .03), (.055, .11), (0, .09)], .008, .002, c), (0, 0, -.32), (0, 0, a)) for a, c in ((0, 'coral'), (120, 'yellow'), (240, 'coral'))]]), Z(0, .02, .245), M)
# cloth: a collar of rags, a cape in strips, a loin's cloth
cape = []; g = rng(2)
for i, x in enumerate((-.19, -.095, 0, .095, .19)):
    L = (.62, .95, .84, 1.0, .58)[i]; n = 9; P_ = []
    for j in range(n): t = j / (n - 1); w = .070 * (1 - .10 * t) * (1 if j < n - 1 else .25); y = .12 + .10 * t + .03 * math.sin(t * 5 + i) - .30 * x * x * 4; cx = x * (1 + .35 * t) + .02 * math.sin(t * 6 + i * 2); z = .14 - L * t - .9 * abs(x) ** 2; P_.append([(cx + w * k, y + .018 * math.cos(k * 2.6 + i), z) for k in (-1, -.35, .35, 1)])
    c = cloth(np.array(P_) + J['Spine2'], VI if i % 2 else '#7440c4', .016, PL); z = (J['Spine2'][2] + .14 - c.p[:, 2]) / L; dye(c, PL, ss(.4, 1, z) * .8); dye(c, 'magenta', ss(.80, .86, z) * .6); u = ss(.10, .42, J['Spine2'][2] - c.p[:, 2] + .06); v = ss(.30, .66, J['Spine2'][2] - c.p[:, 2]); cape.append((c, m.share(c, {'Spine2': 1 - u, 'cape1': u * (1 - v), 'cape2': u * v})))
collar = []
for i, a in enumerate(np.linspace(0, 360, 12)[:-1]): r = math.radians(a); d = V(math.sin(r), -math.cos(r), 0); c = leaf(.24 + .09 * (i % 3 == 0) + .06 * (i % 2), .17, VI if i % 2 else '#7440c4', .22, .10, 4, PL, .35, 0, .012); collar.append((at(c, J['Spine2'] + V(0, .01, .145) + d * V(.085, .07, 0), R(0, 0, a) @ R(38, 0, 0)), a))
def colw(s, a): x = math.sin(math.radians(a)); k = max(0, abs(x) - .4) * 1.0; b = 'Left' if x > 0 else 'Right'; return m.share(s, {'Spine2': 1 - k, b + 'Shoulder': k * .5, b + 'Arm': k * .5})
loin = []; hp = J['Hips']
for i, (a, L) in enumerate(((-28, .40), (0, .52), (28, .36), (90, .30), (152, .44), (180, .34), (208, .46), (270, .32))): r = math.radians(a); d = V(math.sin(r), -math.cos(r), 0); s_ = V(math.cos(r), math.sin(r), 0); P_ = [[hp + d * V(.135, .105, 0) * (1 + .22 * t) + s_ * (k * .060 * (1 - .25 * t) * (1 if t < 1 else .3)) + V(0, 0, .07 - L * t) for k in (-1, 0, 1)] for t in np.linspace(0, 1, 6)]; c = cloth(np.array(P_), PL if i % 2 else VI, .016, PL); dye(c, 'magenta', ss(.82, .9, (hp[2] + .07 - c.p[:, 2]) / L) * .6); loin.append((c, skirtw(m, c, hp[2] + .07, .36, .75)))
belt = at(paint_(turn([(.120, -.028), (.142, -.02), (.142, .02), (.120, .028)], 16, 'leather', (1, .82)), 'leather'), hp + V(0, 0, .075)); buckle = at(metal(turn([(.020, 0), (.045, .004), (.045, .014), (.020, .018)], 10, 'gold'), 'gold'), hp + V(0, -.125, .075), (90, 0, 0)); strap = lock([J['Spine2'] + V(.13, .02, .15), J['Spine2'] + V(.09, -.115, .06), J['Spine2'] + V(-.03, -.135, -.10), J['Spine2'] + V(-.13, -.06, -.22), J['Spine2'] + V(-.12, .08, -.22), J['Spine2'] + V(.02, .13, -.02), J['Spine2'] + V(.13, .03, .15)], [.024] * 7, [.012] * 7, lambda p: p - J['Spine2'], 'leather', None, 14, .1, 5)
# the quiver, across the back, its mouth over the right shoulder
qd = unit(V(-.42, .10, 1)); Mq = aim(qd); qo = J['Spine2'] + V(.045, .185, -.20); qv = turn([(0, -.02), (.058, -.02), (.066, .02), (.060, .10), (.070, .36), (.082, .40), (.082, .43), (.060, .43), (.056, .38)], 11, 'leather'); dye(qv, 'gold', ss(.33, .37, qv.p[:, 2])); dye(qv, 'gold', ss(.04, .02, np.abs(qv.p[:, 2] - .02)) * .8); quiver = at(qv, qo, Mq)
def arrow(l=.62, c='magenta', c2='yellow'): return fuse([pipe([(0, 0, 0), (0, 0, l)], .0105, 5, 2, 'palewood'), at(crisp(turn([(0, .11), (.026, .0), (.0, -.02)], 4, 'bone'), 20), (0, 0, l)), *[at(slab([(0, .0), (.045, -.02), (.045, .07), (0, .10)], .008, .002, q), (0, 0, .02), (0, 0, a)) for a, q in ((0, c), (120, c2), (240, c))]])
arr = [at(at(arrow(.40, *cc), (0, 0, 0), (180, 0, i * 50)), qo + Mq @ V(x, y, .60 + z), Mq @ R(t, r, 0)) for i, (x, y, z, t, r, cc) in enumerate(((.03, .02, .03, 5, -6, ('magenta', 'yellow')), (-.03, .015, -.02, -4, 7, ('turquoise', 'cream')), (.0, -.03, .05, 7, 2, ('magenta', 'yellow')), (-.005, .035, .0, -8, -2, ('coral', 'cream'))))]
# the bow: one great rib, bound at the grip, thorns, a string of light
P_ = [(-STR + .02, 0, -.86), (-STR + .11, 0, -.80), (-.02, 0, -.56), (.055, 0, -.28), (.0, 0, 0), (.055, 0, .28), (-.02, 0, .56), (-STR + .11, 0, .80), (-STR + .02, 0, .86)]; bow = tube(P_, [.012, .020, .034, .036, .024, .036, .034, .020, .012], 8, 28, 'bone', None, ('tip', 'tip'), (0, 1, 0), .8); q = bow.p; dye(bow, 'palewood', ss(.5, .8, np.abs(q[:, 2])) * .7); dye(bow, VI, ss(.09, .06, np.abs(q[:, 2])) * .95); sp = [horn([(.05, 0, z), (.12, 0, z * 1.08), (.13, 0, z * 1.28)], .020, 5, 'bone', 4) for z in (.34, -.34, .20, -.20)]; rn = [at(rune(i, .085, .18, 'magenta', .08, .008), (.028 - .02 * (i % 2), -.030, z), (0, 0, 0)) for i, z in ((2, .42), (5, -.50))]
E = m.hold(fuse([bow, *sp, *rn]), 'Left', k=1.0); Mh = np.stack([V(1, 0, 0), np.cross(V(0, -1, 0), V(1, 0, 0)), V(0, -1, 0)], 1); ends = [GR + Mh @ V(-STR + .02, 0, z) for z in (.85, -.85)]; NK = m.head['nock']; strg = []
for e in ends: s = glow(pipe([e, NK], .0085, 5, 6, LI, ends=(None, None)), '#f0c8ff', .05); u = np.clip(np.linalg.norm(s.p - e, axis=1) / np.linalg.norm(NK - e), 0, 1); strg.append((s, m.share(s, {'LeftHand': 1 - u, 'nock': u})))
AR = m.head['arrow']; shot = at(arrow(.66), AR, aim(V(0, 0, -1)))
parts = [*bones, (sk, 'Head'), (jaw, 'jaw'), *eyes, *teeth, (hood, None), (thru, 'Head'), *cape, *[(c, colw(c, a)) for c, a in collar], *loin, (belt, 'Hips'), (buckle, 'Hips'), (strap, 'Spine2'), (quiver, 'Spine2'), *[(a, 'Spine2') for a in arr], (E, 'LeftHand'), *strg, (shot, 'arrow')]
k = [i for i, (a, b) in enumerate(parts) if b is None][0]; q = hood.p - H; t = ss(.16, .32, q[:, 1]) * ss(.34, .2, q[:, 2]); low = ss(.02, -.10, q[:, 2]) * .8; parts[k] = (hood, m.share(hood, {'Head': (1 - t) * (1 - low), 'tip': t, 'Spine2': (1 - t) * low}))
m.one(parts, reach=.10)
# ---- movements
def cloth_(p, u, k=1.0, back=0): p.rot('cape1', -back + 3 * S_(u, .1) * k, 0, 3 * S_(u) * k); p.rot('cape2', -back * .6 + 6 * S_(u, -.05) * k, 0, 4 * S_(u, -.15) * k); p.rot('tip', 6 * S_(u, .2) * k - back * .4, 0, 6 * S_(u, .05) * k)
def hide(p): setw(p, 'arrow', place(p, 'Spine2') + glob(p, 'Spine2') @ (AR - J['Spine2']) * .35, glob(p, 'Spine2') @ R(0, 0, 0))
def draw(p, k, hold_=1):
    """the string in his fingers (k 1) or at rest (0), the arrow on it if hold_"""
    G = glob(p, 'LeftHand'); L = place(p, 'LeftHand'); n0 = L + G @ (NK - LH); f = place(p, 'RightHand') + glob(p, 'RightHand') @ (np.array([-.085, -.01, -.02]) * big); g0 = L + G @ (GR + V(0, 0, .03) - LH); n = lerp(n0, f, k); setw(p, 'nock', n)
    if hold_: M = least(V(0, 0, -1), unit(g0 - n)); setw(p, 'arrow', n, M)
    else: hide(p)
def life(k=1.0, back=0, free=True):
    def f(u, p, s): cloth_(p, u, k, back); p.rot('jaw', 2 + 2 * S_(u * 2)); hide(p)
    return f
m.nature = dict(crouch=.0, wide=.0, lean={'Spine1': -3, 'Spine2': -2, 'Neck': 3, 'Head': 3}, out=2, also=life())
def bowarm(p, t=1.0):
    o = place(p, 'Spine2'); D = unit(V(.22, -.42, 1)); grip(p, 'Left', o + V(.36, -.14, -.42), D, unit(V(-1, 0, .3)), (.7, .7, -.2))
m.lend('idle', 'idle_look', slow=.75, also=lambda u, p, s: (life(1)(u, p, s), bowarm(p), p.rot('Head', 0, 0, 4 * S_(u)), p.rot('jaw', 14 * bump(u, .62, .65, .70) + 14 * bump(u, .70, .73, .78))))
m.lend('walk', 'walk', slow=1.05, also=lambda u, p, s: (life(1.6, 8)(u, p, s), bowarm(p))); m.lend('run', 'run', slow=.96, less=.95, lean={'Spine1': 4, 'Spine2': 4, 'Neck': -3, 'Head': -3}, also=lambda u, p, s: (life(2, 38)(u, p, s), bowarm(p)))
def seq(t):
    """the hero's drawing and loosing as one line of time: 0 to 1.07 he draws, then looses"""
    return at_time(m, 'bow_draw', t) if t < 1.05 else at_time(m, 'bow_shoot', t - 1.05)
T_ = lambda u: np.interp(u, [0, .10, .52, .60, 1], [0, .18, 1.05, 1.12, 1.75])
DI, UP = V(.22, -.42, 1), V(.26, 0, 1)
def shoot(u, p, s): t = T_(u); cloth_(p, u, 1); p.rot('jaw', 3 + 14 * bump(u, .58, .62, .75)); on = t > .40 and u < .60; k = float(ss(.50, .62, t)) if u < .595 else 0.0; point(p, 'Left', unit(lerp(DI, UP, float(ss(.14, .40, u) * ss(.92, .76, u))))); draw(p, k, on)
I0 = lambda: at_time(m, 'idle_look', 0)
compose(m, 'attack', 1.7, lambda u, s: blend(blend(I0(), seq(T_(u)), float(ss(0, .12, u))), I0(), float(ss(.80, 1, u))), also=shoot); print('    looses at %.2f s' % (.60 * 1.7))
# too near for arrows: he hews with the bow
def hew(u, p, s): cloth_(p, u, 2, 16 * bump(u, .3, .48, .9)); p.rot('jaw', 3 + 20 * bump(u, .3, .46, .8)); point(p, 'Left', DI, max(float(ss(.16, 0, u)), float(ss(.8, 1, u)))); hide(p)
strike(m, 'attack2', 'heavy', .62, .46, 1.25, mirror=True, also=hew)
def call(u, p, s):
    g = key(u, (0, 0), (.38, 1), (.50, 1), (.60, -.5), (.74, -.4), (1, 0)); a = float(ss(0, .2, u) * ss(1, .82, u)); cloth_(p, u, 2, 14 * bump(u, .5, .62, .9)); p.rot('Spine2', -10 * g, -14 * g); p.rot('Head', -10 * g, 8 * g); p.rot('jaw', 3 + 18 * max(g, 0)); bowarm(p); o = place(p, 'Spine2'); q = max(g, 0); l = max(-g, 0) * 2; hang = o + V(-.30, -.10, -.50)
    reach(p, 'Right', lerp(hang, o + V(-.34 + .12 * l, -.24 - .34 * l, .16 + .34 * q), a), unit(V(-.1, -.25 - l, .9 * a + .2 - .8 * l - (1 - a) * 2)), unit(V(.15, -.3 - .4 * l, .9 - 1.4 * l)) if a > .5 else (1, 0, 0), (-.8, .4, -.5)); hide(p)
compose(m, 'cast', 1.25, lambda u, s: I0(), also=call)
# volley: three arrows into the sky, at .82, 1.30 and 1.78 s; they come down where the ring is
REL = (.34, .54, .74); KD = ((0, 0), (.15, 0), (.28, 1), (.34, 1), (.345, .8), (.41, 0), (.49, 1), (.54, 1), (.545, .8), (.61, 0), (.69, 1), (.74, 1), (.745, .8), (.84, .8), (1, .8))
def sky(u, s): k = key(u, *KD); A = blend(seq(.62), seq(1.05), float(k)); return blend(blend(I0(), at_time(m, 'bow_draw', np.interp(u, [0, .12, .16], [0, .4, .62])), float(ss(0, .08, u))) if u < .16 else A, I0(), float(ss(.82, 1, u)))
def volley(u, p, s):
    g = float(ss(.14, .28, u) * ss(.96, .80, u)); [tilt(p, b, rx(-15 * g)) for b in ('Spine', 'Spine1', 'Spine2')]; cloth_(p, u * 3 % 1, 1.4, 6 * g); on = .13 < u < .34 or .42 < u < .54 or .62 < u < .74; k = float(key(u, *KD)) if on else 0.0; p.rot('jaw', 3 + 12 * sum(bump(u, r - .01, r + .01, r + .07) for r in REL)); point(p, 'Left', unit(lerp(DI, rx(-45 * g) @ UP, float(ss(.10, .28, u) * ss(.98, .80, u))))); draw(p, k, on)
compose(m, 'volley', 2.4, sky, also=volley)
m.lend('hit', 'flinch', also=lambda u, p, s: (cloth_(p, u, 2, 20 * bump(u, 0, .25, 1)), p.rot('jaw', 24 * bump(u, 0, .2, .8)), point(p, 'Left', DI, .8), hide(p)))
# death: he falls backwards out of his boots; the boots stay standing, then one tips over
from rig import Pose
P0 = Pose(m); m.lay(P0, *at_time(m, 'fall_back', 0)); BT = {s + 'Foot': (place(P0, s + 'Foot') + V(.03 * x, 0, 0), rz(10 * x)) for s, x in (('Left', 1), ('Right', -1))}
def dead(u, p, s):
    cloth_(p, u, .4, 18 * bump(u, .2, .45, .75)); p.rot('jaw', 6 + 26 * ss(.45, .6, u)); point(p, 'Left', DI, float(ss(.3, 0, u))); hide(p); e = key(u, (0, 0), (.70, 0), (.84, 1.06), (.90, .95), (1, 1))
    for b, (o, M) in BT.items(): t = 82 * e if b[0] == 'R' else 0; setw(p, b, o + V(-.07 * e, 0, -.0 * e) if b[0] == 'R' else o, M @ ry(-t)); p.R[b[:-4] + 'ToeBase'] = np.eye(3)
    p.t['RightFoot'] = p.t['RightFoot'] + glob(p, 'RightLeg').T @ V(0, 0, -.045 * e)
m.lend('death', 'fall_back', also=dead)
at45(m, 'attack', .60, 2.1); at45(m, 'attack2', .46); at45(m, 'cast', .59); m.clips['shoot'] = m.clips['attack']      # the game asks for `shoot` with every arrow
retime(m, 'volley', [(0, 0), (.45, .34), (.45, .74), (1, 1)], 1.8, soft=4); print('    volley: one great arrow, up, at .81 of 1.80 s'); whole(m); m.save(OUT)
