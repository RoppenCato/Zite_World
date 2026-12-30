"""lizardman_warrior: a broad crocodile of a man, green and gold, bone spear, a turtle's shell for a shield with a snail on it, a comb of orange spines down his back, a heavy tail."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
OUT = args()[0]
m = Man(S=1.06, leg=.90, torso=1.02, arm=1.06, shoulder=1.30, neck=1.05, head=1.25, thick=1.24, hand=1.35)
J, S = m.J, m.S; H = J['Head'] + V(0, -.05, .02); Z = lambda x, y, z: H + V(x, y, z); G_, GD, YE, OR = '#66bb3c', '#25875c', '#f2cf5a', 'coral'
hp = J['Hips']; T = [hp + V(0, .10, -.02), hp + V(0, .34, -.13), hp + V(0, .60, -.30), hp + V(0, .86, -.46), hp + V(0, 1.12, -.58), hp + V(0, 1.40, -.64)]; TN = ['tail%d' % i for i in range(1, 6)]
for i, n in enumerate(TN): m.bone(n, TN[i - 1] if i else 'Hips', T[i], T[i + 1], (.13, .11, .085, .06, .04)[i])
m.bone('jaw', 'Head', Z(0, -.02, .035), Z(0, -.42, -.02), .04)
# trunk
def more(f, m):
    f.chain([lerp(hp, T[0], .2), T[1], T[2]], [.150, .125, .100], .07); f.chain([J['Spine2'] + V(0, -.01, .12), J['Neck'] + V(0, -.02, .03), H + V(0, .02, .03)], [.155, .125, .105], .06)
body = m.flesh(2300, G_, chest=1.06, belly=1.02, arms=1.08, legs=1.08, calf=.92, muscle=1.1, hunch=.55, shoulders=1.12, more=more, vox=.017); p = body.p; n = body.normals()
fr = ss(-.35, -.8, n[:, 1]) * ss(.17, .10, np.abs(p[:, 0])) * ss(J['Hips'][2] - .20, J['Hips'][2], p[:, 2]); dye(body, YE, fr); dye(body, GD, ss(.25, .85, n[:, 1] + .3 * n[:, 2]) * .8); arm = np.abs(p[:, 0]) > J['LeftArm'][0] + .04; dye(body, GD, arm * ss(-.1, .7, n[:, 2]) * .6); dye(body, GD, ((np.sin(p[:, 2] * 34) > .45) & (np.abs(p[:, 0]) > .06) & (n[:, 1] > -.3) & ~arm) * .5); dye(body, GD, arm * (np.sin(np.abs(p[:, 0]) * 36) > .5) * ss(-.4, .2, n[:, 2]) * .6)
# the tail's far end
tail = tube([T[1], T[2], T[3], T[4], T[5]], [.118, .100, .074, .046, .016], 10, 16, G_, ends=('round', 'tip')); q = tail.p; nn = tail.normals(); dye(tail, YE, ss(-.3, -.8, nn[:, 2])); dye(tail, GD, ss(.1, .7, nn[:, 2]) * .8); dye(tail, GD, (np.sin(q[:, 1] * 30) > .4) * .5 * ss(-.4, 0, nn[:, 2]))
# the head: a long heavy snout, brows, teeth that show with the mouth shut
f = Field(H - V(.26, .66, .24), H + V(.26, .26, .32), .0115); f.ell(Z(0, .03, .10), (.135, .145, .115)); [f.ell(Z(.075 * x, -.03, .075), (.085, .11, .085), .05) for x in (1, -1)]; f.chain([Z(0, -.10, .105), Z(0, -.27, .080), Z(0, -.45, .072)], [.108, .080, .070], .05, .78); [f.ell(Z(.040 * x, -.50, .092), (.042, .050, .042), .04) for x in (1, -1)]; [f.limb(Z(.045 * x, -.17, .175), Z(.125 * x, -.02, .180), .034, .036, .03) for x in (1, -1)]
[f.ell(Z(.100 * x, -.105, .125), (.046, .044, .042), .02, cut=True) for x in (1, -1)]; [f.ell(Z(.040 * x, -.535, .118), (.014, .016, .012), .01, cut=True) for x in (1, -1)]; f.halve(2, H[2] + .036, 1); f.push(lambda X, Y, Z_: .007 * np.sin((Y - H[1]) * 44) * ss(.12, .06, np.abs(X)) * ss(H[2] + .08, H[2] + .14, Z_))
top = blob(f, 1050, G_); q = top.p - H; dye(top, YE, ss(.075, .045, q[:, 2]) * .9); dye(top, GD, ss(.12, .19, q[:, 2]) * .75); spots(top, GD, 5, 16, .30, .06, ss(.06, .1, q[:, 2]) * .7); dye(top, '#0f5a58', np.exp(-((np.abs(q[:, 0]) - .040) ** 2 + (q[:, 1] + .54) ** 2 + (q[:, 2] - .118) ** 2) / .0004))
f = Field(H - V(.22, .60, .20), H + V(.22, .20, .14), .0115); f.ell(Z(0, .0, .01), (.120, .12, .062)); f.chain([Z(0, -.10, .005), Z(0, -.28, .0), Z(0, -.45, .008)], [.098, .074, .060], .04, .62); f.halve(2, H[2] + .030, -1); low = blob(f, 520, YE); dye(low, '#c2407a', ss(.012, .026, low.p[:, 2] - H[2])); dye(low, G_, ss(.055, .10, np.abs(low.p[:, 0])) * .5)
w_ = lambda y: np.interp(-y, [.10, .27, .45, .52], [.098, .078, .072, .05]); th = []
for i, y in enumerate((-.13, -.20, -.27, -.34, -.41, -.475)):
    for x in (1, -1): k = (1.0, .8, 1.25, .8, 1.1, 1.4)[i] * (1 if x > 0 or i != 3 else .4); th.append((horn([Z(x * w_(y), y, .060), Z(x * (w_(y) + .010), y - .004, .030), Z(x * (w_(y) + .004), y - .008, .040 - .052 * k)], .0155, 5, 'cream', 3), 'Head'))
for y, k in ((-.235, 1.0), (-.375, 1.2)):
    for x in (1, -1): th.append((horn([Z(x * (w_(y) + .004), y, .005), Z(x * (w_(y) + .016), y, .04), Z(x * (w_(y) + .008), y, .045 + .036 * k)], .014, 5, 'cream', 3), 'jaw'))
eyes = [(eye(Z(.098 * x, -.108, .128), .047, (x * .80, -1, .10), 'amber', '#fff0a8', .42, 2.4, .35, GD, .20), 'Head') for x in (1, -1)]
# the comb of spines: leaves of skin, large on the neck
sp = []; g = rng(4)
def spine(o, d, L, w, bone): s = at(slab([(-w * .5, 0), (w * .5, 0), (w * .62, L * .35), (w * .95, L), (w * .1, L * .72), (-w * .45, L * .30)], .03, .008, OR), o - unit(d) * .03, np.stack([V(0, 1, 0) * 1.0 - unit(d) * d[1] / np.linalg.norm(d), np.cross(unit(d), unit(V(0, 1, 0) - unit(d) * unit(d)[1])), unit(d)], 1)); dye(s, YE, ss(.45, 1, ((s.p - o) @ unit(d)) / L)); dye(s, '#b83a6a', ss(.35, 0, ((s.p - o) @ unit(d)) / L) * .8); sp.append((s, bone))
for o, d, L, w, b in ((Z(0, -.02, .19), (0, .35, 1), .13, .10, 'Head'), (Z(0, .09, .185), (0, .7, 1), .19, .12, 'Head'), (Z(0, .16, .08), (0, 1, .55), .22, .13, 'Head'), (J['Neck'] + V(0, .13, .02), (0, 1, .5), .24, .14, 'Neck'), (J['Spine2'] + V(0, .20, .06), (0, 1, .32), .26, .16, 'Spine2'), (J['Spine2'] + V(0, .19, -.12), (0, 1, .15), .23, .15, 'Spine2'), (J['Spine'] + V(0, .16, .10), (0, 1, .1), .19, .14, 'Spine1'), (J['Spine'] + V(0, .145, -.05), (0, 1, .2), .15, .12, 'Spine')): spine(np.asarray(o), V(*d), L, w, b)
for i, t in enumerate((.3, .55, .8)): o = lerp(T[1], T[2], t); spine(o + V(0, .02, .10), V(0, .5, 1), .13 - .01 * i, .11, 'tail2')
for i, t in enumerate((.1, .5, .9)): o = lerp(T[2], T[3], t); spine(o + V(0, .02, .075), V(0, .5, 1), .11 - .012 * i, .09, 'tail3')
# hung about him: a loincloth of leather with bone toggles, one shoulder's plate of shell, cords
def shell(R_, h, n=11, col='turquoise', dark='#12707c', k6=6):
    """a turtle's back: a dome with a scalloped rim, one great plate and a ring of plates upon it"""
    prof = [(R_, 0), (R_ * 1.06, h * .08), (R_ * 1.02, h * .20), (R_ * .84, h * .56), (R_ * .50, h * .84), (0, h * .94)]; d = turn(prof, n * 2, dark, bump=lambda A, z: .035 * np.cos(A * n) * (z < h * .3)); rr = np.hypot(d.p[:, 0], d.p[:, 1]) / R_; dye(d, 'sandstone', ss(.90, 1.0, rr)); L = [d]
    def plate(c, w, tilt, yaw, cc): q = turn([(w, -h * .10), (w * .97, h * .05), (w * .66, h * .17), (w * .28, h * .20), (0, h * .25)], 6, cc); dye(q, 'sunny' if 0 else '#a8ffe0', ss(w * .7, 0, np.hypot(q.p[:, 0], q.p[:, 1])) * .8); L.append(at(crisp(q, 25), c, R(0, 0, yaw) @ R(0, tilt, 0)))
    plate(V(0, 0, h * .86), R_ * .36, 0, 15, col)
    for i in range(k6): a = i * 360 / k6 + 15; plate(V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0) * R_ * .64 + V(0, 0, h * .56), R_ * .30, 33 * h / R_ * 1.9, a, tone(C(col), .92 + .08 * (i % 3), 1, (-14, 8, 0)[i % 3]))
    return fuse(L)
R_ = .40; sh = shell(R_, .20); back = turn([(0, -.015), (R_ * .97, -.01), (R_ * .97, .02), (0, .02)], 16, 'darkleather'); sn = fuse([pipe([(0, -.09, .012), (0, 0, .015), (0, .07, .012)], [.022, .026, .008], 7, 5, 'cream'), at(turn([(.052, -.026), (.060, -.01), (.058, .012), (.030, .030), (0, .034)], 10, 'coral'), (0, .02, .062), (0, 90, 0)), *[pipe([(.012 * x, -.085, .02), (.022 * x, -.115, .062)], [.007, .006], 5, 2, 'cream') for x in (1, -1)], *[ball((.022 * x, -.117, .066), .011, 'ink', 5, 4) for x in (1, -1)]]); sn = at(sn, V(.10, .17, .20), R(-24, 16, 40), 1.7); shield = fuse([sh, back, sn])
x_ = J['LeftForeArm'] * .35 + J['LeftHand'] * .65; Ms = np.stack([V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)], 1); shield = at(shield, x_ + V(.03, -.085, -.02), Ms); 
cl = []
for y0, sg, b in ((-.150, -1, 'front'), (.150, 1, 'back')):
    n = 7; mm = 7; P_ = np.array([[(lerp(-.125, .125, j / (n - 1)) * (1 - .25 * i / (mm - 1)), hp[1] + y0 * (1 + .10 * math.cos(j / (n - 1) * TAU - math.pi)) + sg * (.03 * i / (mm - 1)), hp[2] - .02 - .40 * i / (mm - 1) - (.05 * math.sin(j * 1.9) if i == mm - 1 else 0)) for j in range(n)] for i in range(mm)]); c = cloth(P_, 'darkleather', .02, 'darkleather'); z = (hp[2] - .02 - c.p[:, 2]) / .40; dye(c, 'orange', ss(.60, .66, z) * ss(.86, .80, z)); dye(c, 'leather', ss(.5, 0, z) * .8); cl.append(c)
belt = at(paint_(turn([(.186, -.035), (.202, -.025), (.202, .028), (.186, .035)], 18, 'rope', (1, .84)), 'rope'), hp + V(0, .0, .0)); toggles = [at(ball((0, 0, 0), (.05, .03, .05), 'bone', 8, 6), hp + V(x, -.165 + abs(x) * .12, -.005)) for x in (-.09, 0, .09)]
pad = at(shell(.165, .12, 9, 'orange', '#a03a50', 5), J['RightArm'] + V(-.015, .0, .055), R(8, -38, 0)); cord = lock([J['Spine2'] + V(-.18, -.02, .12), J['Spine2'] + V(-.10, -.17, .06), J['Spine2'] + V(.03, -.185, -.04), J['Spine2'] + V(.14, -.13, -.16), J['Spine2'] + V(.17, .02, -.20), J['Spine2'] + V(.06, .19, -.05), J['Spine2'] + V(-.12, .17, .10), J['Spine2'] + V(-.19, .02, .13)], [.026] * 8, [.012] * 8, lambda p: p - J['Spine2'], 'leather', None, 16, .1, 5)
bands = [(at(turn([(.055, -.04), (.068, -.03), (.066, .03), (.055, .04)], 10, 'gold'), lerp(J['RightForeArm'], J['RightHand'], .72), aim(V(1, 0, 0))), 'RightForeArm'), (at(turn([(.078, -.03), (.09, -.02), (.09, .02), (.078, .03)], 10, 'rope'), lerp(J['LeftLeg'], J['LeftFoot'], .75), aim(V(0, 0, 1))), 'LeftLeg')]
# the spear: a pole with a crooked grain, a great tooth of bone bound on, feathers
shaft = pipe([(0, 0, -.88), (.012, 0, -.3), (-.012, .01, .3), (0, 0, .98)], [.020, .024, .023, .020], 7, 10, 'palewood'); streaks(shaft, 'darkwood', 2, 2, 12, .4); tip = crisp(blade([(.86, -.030, .030, .020), (.99, -.075, .085, .024), (1.06, -.060, .075, .022), (1.20, -.045, .060, .017), (1.36, -.008, .030, .008), (1.44, .012, .016, .002)], 'bone', .22), 24); dye(tip, 'turquoise', ss(.03, .0, np.abs(tip.p[:, 0] - .004)) * ss(.95, 1.0, tip.p[:, 2]) * ss(1.34, 1.2, tip.p[:, 2])); glow(tip, None, .25, ss(.022, .0, np.abs(tip.p[:, 0] - .004)) * ss(.97, 1.02, tip.p[:, 2]) * ss(1.32, 1.2, tip.p[:, 2])); bind = [at(turn([(.026, -.03), (.040, -.02), (.040, .02), (.026, .03)], 8, 'coral'), (0, 0, z)) for z in (.80, .87)]; fe = [at(feather(.26, .075, c, t, .3, 4), (0, 0, .80), R(k, 0, a)) for c, t, k, a in (('orange', 'yellow', 62, 80), ('turquoise', 'cream', 74, 130), ('orange', 'yellow', 70, -60))]
spear = m.hold(fuse([shaft, tip, *bind, *fe, at(ball((0, 0, 0), .034, 'bone', 7, 5), (0, 0, -.89))]), 'Right', k=1.0)
legw = m.wear(body); 
def skirt(c):
    z = ss(.05, .40, hp[2] - c.p[:, 2]) * .75; s = ss(-.06, .06, c.p[:, 0]); fb = np.ones(len(c.p)); return m.share(c, {'Hips': 1 - z * .85, 'LeftUpLeg': z * s * .85, 'RightUpLeg': z * (1 - s) * .85})
parts = [(body, legw), (tail, chainw(m, TN, tail, first='Hips')), (top, 'Head'), (low, 'jaw'), *th, *eyes, *[(s, b) for s, b in sp], (cl[0], skirt(cl[0])), (cl[1], skirt(cl[1])), (belt, 'Hips'), *[(t, 'Hips') for t in toggles], (pad, m.share(pad, {'RightArm': .55, 'RightShoulder': .45})), (cord, m.wear(cord)), *bands, (spear, 'RightHand'), (shield, 'LeftForeArm')]
for s in ('Left', 'Right'): h = m.hand(s, G_, True, 3, 1.0, 'cream', 330); dye(h, GD, ss(.2, .8, h.normals()[:, 2]) * .6); parts.append((h, s + 'Hand')); k = m.foot(s, G_, 1.18, 3, 'cream', 340, 1.28, 1.2); dye(k, GD, ss(.4, .9, k.normals()[:, 2]) * .5); parts.append((k, m.weigh(k.p, [s + 'Foot', s + 'ToeBase'], .012)))
m.one(parts, reach=.14)
# ---- movements
def life(k=1.0, up=0, sw=8, turns_=1, arm=0):
    def f(u, p, s):
        for i, b in enumerate(TN): p.rot(b, -up * (1 if i else .5) + 2.5 * S_(u * turns_, .1 - .1 * i), sw * k * S_(u * turns_, -.10 * i))
        if arm: carry(p, m, 'Right', 'ready', 0, arm); p.rot('RightHand', 0, 5 * S_(u * 2), 0)
        over(p, TN); p.rot('jaw', 3 + 3 * S_(u * 2) * k)
    return f
m.nature = dict(crouch=.09, wide=.07, lean={'Spine1': 9, 'Spine2': 8, 'Neck': -6, 'Head': -4}, out=10, also=life())
m.lend('idle', 'ready', also=life(1, 0, 9)); m.lend('walk', 'walk', slow=1.08, also=life(1, 3, 13, 1, .85)); m.lend('run', 'run', slow=.92, crouch=.11, lean={'Spine1': 14, 'Spine2': 14, 'Neck': -16, 'Head': -10}, also=life(1.2, 14, 10, 1, .75))
def bite(a, b, c, up=8, sw=16):
    def f(u, p, s):
        g = bump(u, a, b, c); [p.rot(n, -up * g, sw * (1 if i % 2 == 0 else .6) * key(u, (0, 0), (a, .7), (b, -1), (1, 0))) for i, n in enumerate(TN)]; over(p, TN); p.rot('jaw', 4 + 26 * g)
    return f
strike(m, 'attack', 'thrust', .31, .45, 1.0, also=bite(.2, .5, .9)); strike(m, 'attack2', 'heavy', .62, .48, 1.3, also=bite(.3, .5, 1, 14)); m.lend('cast', 'cast', also=bite(.2, .5, 1)); m.lend('hit', 'flinch', also=bite(0, .25, 1, -6))
def dead(u, p, s): [p.rot(n, -10 * ss(.3, .7, u), 16 * ss(.2, .8, u)) for i, n in enumerate(TN)]; over(p, TN, .0); lie(p, TN, V(.75, .1, -.05), ss(.35, .66, u), -14); p.rot('jaw', 4 + 12 * ss(.1, .4, u))
m.lend('death', 'fall_back', also=dead)
# dash: draws back low, then runs behind his spear; it is out from .37 to .95 s
def dash(u, s):
    lo = dict(crouch=.09 + .10 * bump(u, .02, .24, .40) + .06 * bump(u, .3, .5, .85), lean={'Spine1': 9 + 12 * ss(.26, .36, u) * ss(1, .85, u), 'Spine2': 8 + 10 * ss(.26, .36, u) * ss(1, .85, u), 'Neck': -6 - 12 * ss(.26, .36, u) * ss(1, .85, u), 'Head': -4 - 8 * ss(.26, .36, u) * ss(1, .85, u)})
    if u < .30: A = at_time(m, 'thrust', .17 * ss(0, .9, u / .30)); return (*A, lo)
    legs = at_time(m, 'sprint', (s - .3) * 1.05, True); arm = at_time(m, 'thrust', key(u, (.30, .17), (.38, .33), (.78, .36), (1, .87))); A = above(legs, arm); k = ss(.78, .92, u); A = blend(A, at_time(m, 'thrust', .87), k) if k else A; k = ss(.38, .30, u); return (*(blend(A, at_time(m, 'thrust', .17), k) if k else A), lo)
compose(m, 'dash', 1.2, dash, also=lambda u, p, s: ([p.rot(n, -10 * bump(u, .25, .5, .95), 14 * S_(s * 3, -.12 * i)) for i, n in enumerate(TN)], over(p, TN), point(p, 'Right', V(0, -1, -.05), ss(.25, .36, u) * ss(1, .85, u)), p.rot('jaw', 4 + 26 * bump(u, .25, .4, .9))))
at45(m, 'attack2', .48); SP = len(m._src('sprint', False)[0]) / 30
retime(m, 'dash', [(0, 0), (1, .27)], .7, 'windup'); LOW = dict(crouch=.12, lean={'Spine1': 21, 'Spine2': 18, 'Neck': -18, 'Head': -12})
compose(m, 'spear_dash', SP / 1.05, lambda u, s: (*above(at_time(m, 'sprint', u * SP, True), at_time(m, 'thrust', .345 + .012 * S_(u * 2))), LOW), loop=True, also=lambda u, p, s: ([p.rot(n, -10, 14 * S_(u, -.12 * i)) for i, n in enumerate(TN)], over(p, TN), point(p, 'Right', V(0, -1, -.05), 1), p.rot('jaw', 26 + 4 * S_(u * 2)))); print('    windup is held, spear_dash goes round')
whole(m); m.save(OUT)
