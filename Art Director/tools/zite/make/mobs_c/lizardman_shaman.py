"""lizardman_shaman: a thin old chameleon in a mantle of feathers. High casque, eyes on turrets that look two ways, a tail rolled up like a snail, a staff of three carved faces."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
OUT = args()[0]
m = Man(S=1.04, leg=.94, torso=1.0, arm=1.14, shoulder=.86, neck=1.35, head=1.35, thick=.90, hand=1.55)
J, S = m.J, m.S; H = J['Head'] + V(0, -.05, .02); Z = lambda x, y, z: H + V(x, y, z); TE, VI, PI, CR = '#27b8a0', '#7a48c8', '#ff7fae', '#ffe6b0'
hp = J['Hips']; T = [hp + V(0, .08, -.03), hp + V(0, .28, -.13), hp + V(0, .50, -.22), hp + V(0, .74, -.24), hp + V(0, .96, -.14)]; TN = ['tail1', 'tail2', 'tail3', 'tail4']
for i, n in enumerate(TN): m.bone(n, TN[i - 1] if i else 'Hips', T[i], T[i + 1], (.09, .075, .06, .05)[i])
m.bone('jaw', 'Head', Z(0, -.02, .03), Z(0, -.26, -.01), .03); m.bone('fan', 'Head', Z(0, .10, .22), Z(0, .20, .60), .05); m.bone('dew', 'jaw', Z(0, -.10, -.02), Z(0, -.12, -.20), .03); m.pair('eye', 'Head', Z(.10, -.085, .125), Z(.22, -.13, .14), .03)
def more(f, m): f.chain([hp + V(0, .02, -.02), T[0], T[1]], [.105, .095, .075], .05); f.chain([J['Spine2'] + V(0, .0, .10), J['Neck'] + V(0, -.03, .04), H + V(0, .02, .04)], [.105, .080, .075], .05)
body = m.flesh(1700, TE, chest=.92, belly=1.12, arms=.84, legs=.86, calf=.8, muscle=.6, hunch=.75, more=more, vox=.0155); p = body.p; n = body.normals(); arm = np.abs(p[:, 0]) > J['LeftArm'][0] + .03
def stripes(s, f=26, ax=2, k=.75): q = s.p; dye(s, VI, ss(.25, .75, np.sin(q[:, ax] * f + 2.2 * noise(q[:, 0] * 7, q[:, 1] * 7, q[:, 2] * 7))) * k); return s
dye(body, VI, ss(.25, .75, np.sin(p[:, 2] * 27 + 2 * noise(p[:, 0] * 7, p[:, 1] * 7, p[:, 2] * 7))) * .8 * ~arm); dye(body, VI, ss(.2, .7, np.sin(np.abs(p[:, 0]) * 40)) * .8 * arm); dye(body, CR, ss(-.35, -.8, n[:, 1]) * ss(.13, .07, np.abs(p[:, 0])) * (p[:, 2] > hp[2] - .1))
# the tail: out, up, and rolled in
C0 = T[4] + V(0, .06, .20); sp_ = [T[1], T[2], T[3]] + [C0 + V(.012 * i, math.sin(a) * R_, -math.cos(a) * R_) for i, (a, R_) in enumerate((math.radians(20 + 62 * j), .215 * (1 - j / 13.0)) for j in range(11))]
tail = tube(sp_, np.concatenate([[.078, .070, .064], np.linspace(.060, .022, 11)]), 9, 46, TE, ends=('round', 'round')); u_ = np.arange(len(tail.p)); dye(tail, VI, (np.sin(np.repeat(np.linspace(0, 40, len(tail.p) // 9 + 1), 9)[:len(tail.p)]) > .2) * .8); tw = chainw(m, TN, tail, first='Hips'); roll = (tail.p[:, 1] > T[3][1] + .02).astype(float); tw = tw * (1 - roll); tw[m.ix('tail4')] += roll
# the head: a casque like a helmet's comb, a beak of a mouth with a sly line, turrets
f = Field(H - V(.24, .42, .24), H + V(.24, .34, .48), .0112); f.ell(Z(0, .01, .10), (.118, .135, .110)); f.chain([Z(0, -.02, .16), Z(0, .10, .27), Z(0, .19, .37)], [.090, .062, .022], .05, .55, (1, 0, 0)); f.chain([Z(0, -.10, .085), Z(0, -.24, .068), Z(0, -.31, .055)], [.092, .070, .044], .05, .80); f.limb(Z(0, -.17, .150), Z(0, -.31, .100), .022, .020, .03)
[f.limb(Z(.080 * x, -.12, .160), Z(.055 * x, .12, .30), .022, .016, .03) for x in (1, -1)]; [f.ell(Z(.030 * x, -.325, .085), (.010, .012, .009), .008, cut=True) for x in (1, -1)]; f.halve(2, H[2] + .030, 1); top = blob(f, 950, TE); q = top.p - H; stripes(top, 30, 1, .7); dye(top, CR, ss(.062, .040, q[:, 2])); dye(top, PI, ss(.20, .38, q[:, 2]) * .85); dye(top, 'yellow', ss(.33, .40, q[:, 2]) * .8)
f = Field(H - V(.22, .42, .22), H + V(.22, .20, .12), .0112); f.ell(Z(0, .0, .005), (.105, .11, .055)); f.chain([Z(0, -.10, .0), Z(0, -.23, .004), Z(0, -.29, .012)], [.084, .060, .036], .04, .60); f.halve(2, H[2] + .026, -1); low = blob(f, 380, CR); dye(low, '#d84a88', ss(.008, .022, low.p[:, 2] - H[2])); dye(low, TE, ss(.05, .09, np.abs(low.p[:, 0])) * .7)
dew = lock([Z(0, -.14, -.02), Z(0, -.17, -.09), Z(0, -.13, -.18), Z(0, -.10, -.24)], [.05, .10, .075, .012], [.05, .045, .03, .01], (1, 0, 0), PI, 'orange', 6, .2, 6)
tur, eyes = [], []
for x, b, lk in ((1, 'eyeL', V(.55, -1, .35)), (-1, 'eyeR', V(-1, -.75, -.10))):
    o, e = m.head[b], m.tip[b]; tur.append((stripes(fuse([pipe([o - (e - o) * .3, lerp(o, e, .6)], [.078, .062], 10, 3, TE, ends=(None, 'round')), ball(lerp(o, e, .62), .066, TE, 11, 8)]), 60, 0, .5), b)); eyes.append((eye(lerp(o, e, .62) + unit(lk) * .018, .060, lk, 'orange', '#fff2b8', .36, 1.0, .5, VI, .10, size=.95), b))
tongue = lock([Z(0, -.20, .030), Z(.02, -.33, .035), Z(.03, -.40, .0)], [.030, .030, .035], [.012, .012, .014], (0, 0, 1), 'rose', None, 5, .2, 5)
# feathers: a fan behind the casque, a mantle on the shoulders
fan = []; g = rng(5); cols = [('coral', 'yellow'), (PI, CR), ('orange', 'yellow'), (VI, PI)]
for i, a in enumerate(np.linspace(-68, 68, 9)): k = 1 - .36 * abs(a) / 68; c, t = cols[(i * 3) % 4]; s = feather(.50 * k, .135, c, t, -.10, 5); fan.append(at(s, Z(math.sin(math.radians(a)) * .05, .105 + .01 * (i % 2), .23), R(0, a, 0) @ R(-90 - 16, 0, 0)))
band = at(paint_(turn([(.105, -.022), (.122, -.015), (.122, .018), (.105, .024)], 14, 'gold', (1, 1.05)), 'gold'), Z(0, .055, .225), R(-38, 0, 0)); jewel = glow(at(gem(.05, .024, 5, 'lime', seed=3, a=.1), Z(0, -.085, .215), R(60, 0, 0)), None, .12)
man_ = []; sh = J['Spine2'] + V(0, .015, .13)
for row, (cnt, L, z, R_, tilt) in enumerate(((13, .40, -.03, .155, 28), (11, .30, .035, .125, 40), (9, .20, .09, .095, 52))):
    for i in range(cnt):
        a = (i + .5 * (row % 2)) / cnt * 360; fr = .5 + .5 * math.cos(math.radians(a)); d = V(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0); l = L * (1 - .35 * fr) * g.uniform(.9, 1.1); c, t = (('#2a8fc8', 'turquoise'), ('coral', 'yellow'), (PI, CR))[row]; s = feather(l, .135 - .02 * row, c, t, .10, 4); man_.append((at(s, sh + d * V(1.45, .95, 0) * R_ + V(0, .02, z), R(0, 0, a) @ R(90 - tilt - 14 * fr, 0, 0)), a))
# apron, belt, bangles
n_ = 7; ap = []
for y0, sg, L, w in ((-.115, -1, .62, .135), (.135, 1, .40, .13)):
    P_ = np.array([[(lerp(-w, w, j / (n_ - 1)) * (1 + .18 * i / 8), hp[1] + y0 * (1.12 if 1 < j < 5 else 1) + sg * .045 * i / 8, hp[2] + .01 - L * i / 8 + (.06 * abs(j - 3) / 3 if i == 8 else 0)) for j in range(n_)] for i in range(9)]); c = cloth(P_, '#8a2f6e', .018, '#5a2a68'); z = (hp[2] - c.p[:, 2]) / L; dye(c, 'orange', ss(.80, .84, z)); dye(c, 'yellow', ss(.70, .72, z) * ss(.79, .77, z)); dye(c, 'orange', ss(.035, .02, np.abs(np.abs(c.p[:, 0]) - w * .82 - .02 * z)) * .8); ap.append((c, L))
run = at(rune(4, .125, .15, 'lime', .1, .010), V(0, hp[1] - .172, hp[2] - .125), R(-4, 0, 0))
cl_ = ap[0][0].p; md = np.median(run.p[:, 1])      # the sign lies on the apron's folds
for q in run.p: d = np.hypot(cl_[:, 0] - q[0], cl_[:, 2] - q[2]); i_ = np.argsort(d)[:10]; w_ = 1 / (d[i_] + .01); q[1] += np.minimum((cl_[i_, 1] * w_).sum() / w_.sum(), cl_[i_[:4], 1].min()) - .010 - md
belt = at(paint_(turn([(.128, -.04), (.148, -.025), (.148, .03), (.128, .04)], 16, 'rope', (1, .88)), 'rope'), hp + V(0, .01, .015)); gourd = at(turn([(0, -.11), (.055, -.09), (.066, -.05), (.040, -.005), (.034, .02), (.045, .045), (.018, .06), (.016, .085)], 9, 'amber'), hp + V(-.15, -.02, -.07), (8, 14, 0)); skull = ball(hp + V(.14, -.06, -.045), (.045, .05, .045), 'bone', 7, 5)
bang = [(at(turn([(.034, -.03), (.052, -.022), (.052, .022), (.034, .03)], 9, 'gold'), lerp(J[s + 'ForeArm'], J[s + 'Hand'], .80), aim(V(1, 0, 0))), s + 'ForeArm') for s in ('Left', 'Right')]
# the staff: a pole of three faces, one laughs, one sleeps, one shouts; a green sign burns on top
def face(h, w, col, k):
    f = Field(V(-w, -w * 1.3, -.02), V(w, w, h + .02), w * .085); f.box((0, 0, h / 2), (w * .60, w * .52, h * .46), rd=w * .22, k=.0); f.limb((-w * .5, -w * .44, h * .74), (w * .5, -w * .44, h * .74), w * .17, w * .17, w * .1); f.limb((0, -w * .5, h * .70), (0, -w * .72, h * .46), w * .13, w * .19, w * .08)
    if k == 0: f.limb((-w * .34, -w * .62, h * .26), (w * .34, -w * .62, h * .26), w * .13, w * .13, w * .03, cut=True); f.limb((0, -w * .62, h * .16), (0, -w * .62, h * .24), w * .16, w * .16, w * .03, cut=True)
    elif k == 1: f.limb((-w * .30, -w * .58, h * .20), (w * .30, -w * .58, h * .20), w * .06, w * .06, w * .03, cut=True)
    else: f.ell((0, -w * .60, h * .20), (w * .24, w * .3, h * .15), w * .04, cut=True)
    s = blob(f, 330, col); dye(s, 'darkwood', ss(-w * .47, -w * .40, s.p[:, 1]) * ss(h * .4, h * .3, s.p[:, 2]) * ss(w * .4, w * .3, np.abs(s.p[:, 0])) * .9); E = [ball((x * w * .32, -w * .50, h * .575), (w * .13, w * .08, h * (.09 if k != 1 else .03)), 'lime' if k != 1 else 'ink', 7, 4) for x in (1, -1)]
    if k != 1: E = [glow(e, None, .15) for e in E]
    return fuse([s, *E])
pole = pipe([(0, 0, -.98), (.015, 0, -.3), (-.01, 0, .25), (0, 0, .62)], [.024, .027, .028, .028], 7, 9, 'wood'); streaks(pole, 'palewood', 1, 2, 14, .4); st = [pole, at(face(.17, .125, 'coral', 0), (0, 0, .38)), at(face(.15, .115, 'turquoise', 1), (0, 0, .55), (0, 0, 9)), at(face(.18, .130, 'amber', 2), (0, 0, .70), (0, 0, -7)), at(horn([(.07, 0, .06), (.17, 0, .10), (.20, 0, .22)], .032, 6, 'bone'), (0, 0, .76)), at(horn([(-.07, 0, .06), (-.17, 0, .10), (-.20, 0, .20)], .032, 6, 'bone'), (0, 0, .76))]
st += [at(feather(.30, .085, c, t, -.08, 4), (0, .02, .86), R(0, a, 0) @ R(-102, 0, 0)) for a, c, t in ((-34, 'coral', 'yellow'), (0, PI, CR), (34, VI, PI))]; st += [at(feather(.20, .07, c, t, .2, 4), (0, 0, .37), R(64, 0, a)) for a, c, t in ((100, 'orange', 'yellow'), (150, '#2a8fc8', 'turquoise'), (-100, PI, CR))]; orb = glow(at(gem(.15, .05, 6, 'lime', seed=8, a=.1), (0, -.02, .88)), None, .1)
staff = m.hold(fuse(st + [orb]), 'Right', slide=.02); m.marks['tip'] = ('RightHand', m.hold(ball((0, -.02, .955), .001, n=3, m=2), 'Right', slide=.02).p.mean(0))      # in the green stone: there his spells gather
def skirt(c, L): z = ss(.05, .40, hp[2] - c.p[:, 2]) * .8; s = ss(-.05, .05, c.p[:, 0]); return m.share(c, {'Hips': 1 - z, 'LeftUpLeg': z * s, 'RightUpLeg': z * (1 - s)})
def mantle(s, a):
    x = math.sin(math.radians(a)); k = max(0, abs(x) - .45) * .75; b = 'LeftShoulder' if x > 0 else 'RightShoulder'; b2 = 'LeftArm' if x > 0 else 'RightArm'; return m.share(s, {'Spine2': 1 - k, b: k * .5, b2: k * .5})
parts = [(body, m.wear(body)), (tail, tw), (top, 'Head'), (low, 'jaw'), (tongue, 'jaw'), (dew, 'dew'), *tur, *eyes, *[(q, 'fan') for q in fan], (band, 'Head'), (jewel, 'Head'), *[(s, mantle(s, a)) for s, a in man_], *[(c, skirt(c, L)) for c, L in ap], (run, skirt(run, .6)), (belt, 'Hips'), (gourd, 'Hips'), (skull, 'Hips'), *bang, (staff, 'RightHand')]
for s in ('Left', 'Right'): h = m.hand(s, TE, s == 'Right', 3, 1.0, 'cream', 330, 1.15, .035); parts.append((h, s + 'Hand')); k = m.foot(s, TE, 1.18, 3, 'cream', 300, 1.25, 1.15); parts.append((k, m.weigh(k.p, [s + 'Foot', s + 'ToeBase'], .012)))
m.one(parts, reach=.13)
# ---- movements
def ey(p, u, k=1.0): p.rot('eyeL', 26 * key(u, (0, 0), (.15, 1), (.35, 1), (.42, -.7), (.7, -.7), (.8, .4), (1, 0)) * k, 20 * key(u, (0, 0), (.25, -1), (.5, .8), (.8, .8), (1, 0)) * k); p.rot('eyeR', 24 * key(u, (0, 0), (.22, -1), (.45, -.6), (.55, 1), (.85, .8), (1, 0)) * k, 22 * key(u, (0, 0), (.1, .8), (.5, -.9), (.62, -.9), (1, 0)) * k)
def life(k=1.0, up=0, sw=7, arm=0, fan_=0, tilt=None):
    def f(u, p, s):
        for i, b in enumerate(TN): p.rot(b, -up * .6 + 2 * S_(u, .1 - .1 * i), sw * k * S_(u, -.10 * i))
        if arm: carry(p, m, 'Right', 'ready', 0, arm)
        point(p, 'Right', tilt or V(-.30, -.10, 1), .9); over(p, TN); p.rot('jaw', 2 + 2 * S_(u * 2)); p.rot('dew', 9 * S_(u * 2, .2), 0, 5 * S_(u)); p.rot('fan', fan_ + 4 * S_(u, .3)); ey(p, u)
    return f
m.nature = dict(crouch=.05, wide=.03, lean={'Spine': 6, 'Spine1': 14, 'Spine2': 16, 'Neck': -14, 'Head': -16}, out=14, also=life())
m.lend('idle', 'idle_look' if 0 else 'ready', slow=1.15, also=life(1, 0, 9)); m.lend('walk', 'sneak_walk' if 0 else 'walk', slow=1.22, also=life(1, 4, 10, .8)); m.lend('run', 'run', slow=.98, less=.85, also=life(1.3, 14, 9, .8))
def swing(u, p, s, up=True): g = bump(u, .15, .45, .95); up and point(p, 'Right', V(-.30, -.10, 1), .9 * max(ss(.22, 0, u), ss(.74, 1, u))); [p.rot(n, -7 * g, 14 * key(u, (0, 0), (.3, 1), (.5, -1), (1, 0))) for n in TN]; over(p, TN); p.rot('jaw', 3 + 22 * g); p.rot('fan', -24 * g); ey(p, u, .5); p.rot('dew', -20 * g)
strike(m, 'attack', 'chop', .95, .47, 1.15, end=2.2, also=swing); strike(m, 'attack2', 'thrust', .31, .46, 1.1, also=swing)
def spell(u, s): return blend(at_time(m, 'ready', 0), at_time(m, 'cast', np.interp(u, [0, .5, 1], [0, .46, 1.03])), bump(u, 0, .4, 1.0) * .4)
def cast(u, p, s):
    g = key(u, (0, 0), (.36, 1), (.44, 1), (.54, -.4), (.72, -.4), (1, 0)); a = bump(u, 0, .3, 1.0); o = place(p, 'Spine2'); swing(u, p, s, False); grip(p, 'Right', o + V(-.42 + .1 * abs(g), -.30 + .10 * g, -.05 + .22 * max(g, 0)), unit(V(-.05, -.25 - .55 * max(-g, 0) + .25 * max(g, 0), 1)), (1, -.2, 0), (-.6, .6, -.5)); reach(p, 'Left', o + V(.30 - .16 * max(-g, 0), -.38 + .22 * g - .22 * max(-g, 0), .05 + .28 * max(g, 0)), unit(V(.25, -1 + .9 * max(g, 0), .1 + 1.0 * max(g, 0))), (0, -1, -.3), (.8, .5, -.4))
compose(m, 'cast', 1.2, spell, also=cast)
def rain(u, p, s):
    g = key(u, (0, 0), (.14, -.6), (.36, 1), (.74, 1), (.86, -.3), (1, 0)); a = ss(.0, .16, u) * ss(1, .88, u); q = 3 * S_(s * 4) * max(g, 0); p.rot('Spine1', -20 * g); p.rot('Spine2', -20 * g, 0, q); p.rot('Neck', -8 * g); p.rot('Head', -6 * g); p.rot('fan', -30 * max(g, 0) + 5 * S_(s * 6) * max(g, 0)); p.rot('jaw', 3 + 30 * max(g, 0)); p.rot('dew', -10 + 14 * S_(s * 5)); ey(p, (s * .9) % 1, 1.2); [p.rot(n, -9 * max(g, 0), 10 * S_(s * 1.5, -.1 * i)) for i, n in enumerate(TN)]; over(p, TN); o = place(p, 'Spine2')
    d = unit(V(.06 * S_(s * 3), .05 - .15 * min(g, 0), 1)); c = lerp(o + V(-.16, -.42, -.10), o + V(0, -.16, .62), max(g, 0)) + V(0, 0, .02 * S_(s * 4)); grip(p, 'Right', lerp(o + V(-.42, -.30, -.05), c + V(-.05, 0, .06), a), d, (1, -.3, 0), (-.8, .1, -.4)); reach(p, 'Left', lerp(o + V(.30, -.36, -.05), c + V(.09, -.01, -.16), a), unit(V(-.8, -.4, .25)), (-.3, .9, 0) if 0 else (-.4, 1, 0), (.8, .1, -.4))
compose(m, 'rain', 2.2, lambda u, s: (*at_time(m, 'ready', 0), dict(crouch=.05 + .10 * bump(u, 0, .14, .32) + .08 * bump(u, .76, .86, 1))), also=rain)
m.lend('hit', 'flinch', also=lambda u, p, s: (swing(u, p, s), over(p, TN)))
m.lend('death', 'fall_back', also=lambda u, p, s: (point(p, 'Right', V(-.30, -.10, 1), .9 * ss(.25, 0, u)), over(p, TN, .0), lie(p, TN, V(.8, .2, -.02), ss(.35, .66, u)), p.rot('jaw', 14 * ss(.1, .4, u)), p.rot('fan', -40 * ss(.4, .7, u)), ey(p, u, 1.3), p.rot('dew', 30 * u)))
retime(m, 'cast', [(0, .42), (.36, .54), (.62, .72), (1, 1)], .6, 'cast_go'); compose(m, 'cast', 1.8, lambda u, s: spell(.40, s), loop=True, also=lambda u, p, s: (sway(cast, .40, .03, 1.3)(u, p, s), [p.rot(n, 0, 12 * S_(u, -.12 * i)) for i, n in enumerate(TN)], p.rot('dew', 14 * S_(u * 3)), p.rot('fan', -26 + 6 * S_(u * 4)), p.rot('jaw', 14 + 9 * S_(u * 5)), over(p, TN))); retime(m, 'rain', [(0, 0), (1, 1)], 2.2, 'healing_rain'); del m.clips['rain']
at45(m, 'attack', .47); at45(m, 'attack2', .46); whole(m); m.save(OUT)
