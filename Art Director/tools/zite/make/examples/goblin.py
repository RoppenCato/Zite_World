"""The example of a man-like foe: goblin_scavenger."""
from zw import *; from rig import *; from man import *
OUT = args()[0]
m = Man(S=.70, leg=.74, torso=.92, arm=1.12, shoulder=1.0, neck=.45, head=1.7, thick=1.22, hand=1.45)
J, S = m.J, m.S; H = J['Head']; Z = lambda x, y, z: H + V(x, y, z)
m.bone('jaw', 'Head', Z(0, -.02, .03), Z(0, -.16, .0), .03); m.pair('ear', 'Head', Z(.13, .01, .15), Z(.40, .06, .24), .03); m.bone('sack', 'Spine2', J['Spine2'] + V(0, .14, .10), J['Spine2'] + V(0, .30, -.12), .12)
SK, DK = 'goblin', '#4f9a4a'
# the head: a broad wedge, brows and a long nose
f = Field(H - .30, H + .42, .0095); f.ell(Z(0, .02, .17), (.150, .150, .140)); f.ell(Z(0, -.045, .10), (.150, .110, .085), .05); f.ell(Z(0, -.09, .045), (.090, .070, .045), .04)      # skull, cheeks, chin
for x in (1, -1): f.limb(Z(.02 * x, -.135, .175), Z(.115 * x, -.085, .225), .026, .020, .02); f.ell(Z(.098 * x, -.085, .10), (.045, .045, .038), .03); f.ell(Z(.062 * x, -.135, .150), (.044, .040, .040), .015, cut=True)
f.chain([Z(0, -.130, .165), Z(0, -.205, .135), Z(0, -.255, .085)], [.028, .032, .038], .02); f.ell(Z(.026, -.215, .092), (.020, .022, .016), .012); f.ell(Z(-.026, -.215, .092), (.020, .022, .016), .012)
f.limb(Z(-.085, -.130, .062), Z(0, -.165, .048), .011, .013, .012, cut=True); f.limb(Z(.085, -.130, .062), Z(0, -.165, .048), .011, .013, .012, cut=True)
head = blob(f, 1500, SK); q = head.p - H; dye(head, '#d8d05a', ss(.10, .02, q[:, 2]) * ss(0, -.1, q[:, 1]) * .5); dye(head, '#ff8a5a', np.exp(-((q - V(0, -.255, .085)) ** 2).sum(1) / .0022) * .75); dye(head, '#4c2a4a', ((np.abs(q[:, 2] - (.050 + np.abs(q[:, 0]) * .16)) < .010) & (q[:, 1] < -.09) & (np.abs(q[:, 0]) < .095)).astype(float) * .9); spots(head, DK, 3, 22, .32, .06, ss(-.05, .1, q[:, 1]) * .7 + .15)
eyes = [eye(Z(.062 * x, -.118, .150), .036, (x * .15, -1, .02), 'amber', '#fff2c0', .36, 1.5, .35, DK, .20 + .1 * (x > 0)) for x in (1, -1)]
teeth = [horn([Z(x, -.142 + abs(x) * .28, .040), Z(x, -.150 + abs(x) * .28, .070), Z(x * 1.02, -.146 + abs(x) * .28, .095)], .010, 5, 'cream', 3) for x in (-.058, .052, .022)]
ear = fuse([leaf(.33, .16, SK, .10, .35, 6, '#ff9a7a', .34, 0, .012)]); ear = at(ear, Z(.118, .0, .155), R(18, 0, 100) @ R(0, 35, 0)); ring = metal(turn([(.018, 0), (.024, .004), (.018, .008)], 8, 'gold'), 'gold'); earL = fuse([ear, at(ring, Z(.24, .01, .150), (80, 0, 20))]); earR = mirror(ear)
# the hood: patched red cloth with a long tip that hangs
f = Field(H - .40, H + .55, .012); f.ell(Z(0, .035, .175), (.172, .165, .160)); f.chain([Z(0, .12, .26), Z(.02, .22, .27), Z(.05, .30, .18), Z(.05, .33, .08)], [.10, .07, .045, .022], .06); f.ell(Z(0, .02, -.03), (.20, .165, .09), .05); f.ell(Z(0, -.15, .115), (.135, .16, .165), .02, cut=True); [f.limb(Z(.10 * x, -.01, .150), Z(.30 * x, .02, .17), .040, .055, .01, cut=True) for x in (1, -1)]
hood = crisp(blob(f, 1000, 'red', 1), 60); q = hood.p - H; dye(hood, '#8f2f5a', ss(.02, -.05, q[:, 2]) * .5); dye(hood, 'amber', ((np.abs(q[:, 0] + .07) < .045) & (np.abs(q[:, 2] - .27) < .04)).astype(float)); dye(hood, 'yellow', ss(.022, .0, np.abs(q[:, 2] + .085)) * .9)
body = m.flesh(1900, SK, chest=.92, belly=1.12, arms=.92, legs=.9, muscle=.8, hunch=.8, vox=.0125); dye(body, '#d8d05a', ss(-.03, -.12, body.p[:, 1]) * ss(.1, 0, np.abs(body.p[:, 0])) * .5)
# the tunic, a belt, a sack
B = J['Spine']; f = Field(B - .45, B + .55, .0125); f.ell(B + V(0, -.012, .02), (.175, .150, .17)); f.ell(J['Spine2'] + V(0, .012, .02), (.190, .150, .155), .06); f.chain([B + V(0, 0, -.05), J['Hips'] + V(0, 0, -.13)], [.165, .200], .05); f.halve(2, J['Hips'][2] - .13, 1)
for x in (1, -1): f.limb(J['LeftArm'] * [x, 1, 1] + V(-.04 * x, 0, 0), J['LeftArm'] * [x, 1, 1] + V(.10 * x, 0, -.004), .074, .078, .03)
f.push(lambda X, Y, Z: .010 * np.sin(np.arctan2(Y, X) * 9) * ss(B[2] - .02, J['Hips'][2] - .12, Z)); tun = crisp(blob(f, 1100, 'darkleather', 1), 55); q = tun.p; dye(tun, 'leather', ss(B[2] + .02, B[2] + .30, q[:, 2]) * .8); dye(tun, 'amber', ss(.024, .008, np.abs(q[:, 2] - (J['Hips'][2] - .115))) * .8); dye(tun, 'violet', ((np.abs(q[:, 0] - .09) < .045) & (np.abs(q[:, 2] - B[2] - .11) < .05) & (q[:, 1] < 0)).astype(float) * .9)
belt = at(paint_(turn([(.172, -.025), (.185, -.02), (.185, .02), (.172, .025)], 18, 'palewood', (1, .88)), 'rope'), B + V(0, -.008, -.055)); buck = at(metal(box((.075, .025, .065), .010), 'bronze'), B + V(0, -.172, -.055))
f = Field(J['Spine2'] + V(-.3, -.05, -.42), J['Spine2'] + V(.3, .5, .3), .013); f.ell(J['Spine2'] + V(0, .235, -.09), (.165, .125, .165)); f.limb(J['Spine2'] + V(0, .20, .05), J['Spine2'] + V(.0, .19, .15), .05, .035, .05); f.ell(J['Spine2'] + V(0, .19, .17), (.065, .055, .03), .02); sack = blob(f, 500, 'straw', 1); spots(sack, 'palewood', 2, 9, .4); patch = at(box((.10, .012, .10), .004, 'turquoise'), J['Spine2'] + V(.05, .362, -.10), (0, 12, 8)); strap = lock([J['Spine2'] + V(.02, .19, .13), J['Spine2'] + V(.13, .05, .17), J['Spine2'] + V(.12, -.13, .08), J['Spine2'] + V(-.02, -.155, -.05), J['Spine2'] + V(-.16, -.09, -.17)], [.022] * 5, [.010] * 5, lambda p: p - (J['Spine2'] + V(0, .02, .0)), 'leather', None, 8, .1, 6)
# rags round shins and wrists, the blade
wrap = [at(turn([(.050 * w, -.05), (.060 * w, -.02), (.056 * w, 0), (.064 * w, .025), (.052 * w, .05)], 9, 'linen'), p, aim(d)) for w, p, d in [(1.0, lerp(J[s + 'ForeArm'], J[s + 'Hand'], .72), J[s + 'Hand'] - J[s + 'ForeArm']) for s in ('Left', 'Right')] + [(1.12, lerp(J[s + 'Leg'], J[s + 'Foot'], .62), V(0, 0, 1)) for s in ('Left', 'Right')]]
blade_ = blade([(.07, -.028, .034, .010), (.30, -.034, .052, .010), (.42, -.030, .060, .009), (.52, .0, .042, .007), (.60, .040, .043, .002)], sharp=.3, steel='iron'); spots(blade_, 'copper', 5, 14, .45); grip = [pipe([(0, 0, -.09), (0, 0, .07)], .019, 7, 4, 'leather'), metal(box((.15, .035, .028), .008, at_=(.005, 0, .075)), 'bronze'), metal(ball((0, 0, -.10), .028, n=8, m=6), 'bronze')]
knife = m.hold(fuse([blade_, *grip]), 'Right', k=1.1)
parts = [(body, m.wear(body)), (head, None), (tun, m.wear(tun, .03)), *[(e, 'Head') for e in eyes], (hood, 'Head'), *[(t, 'jaw') for t in teeth], (earL, m.share(earL, {'earL': 1})), (earR, 'earR'), (belt, 'Spine'), (buck, 'Spine'), (sack, 'sack'), (patch, 'sack'), (strap, m.wear(strap)), (knife, 'RightHand')]
for s in ('Left', 'Right'): h = m.hand(s, SK, True, 3, 1.0, '#5a4a6a', 380); parts.append((h, s + 'Hand')); F_ = m.foot(s, SK, 1.25, 3, '#5a4a6a', 340); parts.append((F_, m.weigh(F_.p, [s + 'Foot', s + 'ToeBase'], .012)))
for w, b in zip(wrap, ('LeftForeArm', 'RightForeArm', 'LeftLeg', 'RightLeg')): parts.append((w, b))
q = head.p - H; ja = ss(.052, .034, q[:, 2]) * ss(-.02, -.09, q[:, 1]); parts[1] = (head, m.share(head, {'Head': 1 - ja, 'jaw': ja}))
m.one(parts, reach=.10)
def life(k=1.0):
    def f(u, p, s): p.rot('earL', 0, 0, 0); p.lift('earL', 8 * S_(u) * k); p.lift('earR', 8 * S_(u, .1) * k); p.rot('sack', 5 * S_(u, .2) * k)
    return f
S_ = lambda u, a=0: math.sin(TAU * (u + a))
m.nature = dict(crouch=.055, wide=.03, lean={'Spine1': 12, 'Spine2': 12, 'Neck': -14, 'Head': -10}, out=6, also=life())
m.lend('idle', 'ready'); m.lend('walk', 'sneak_walk', slow=.8); m.lend('run', 'run', slow=.85); m.lend('attack', 'cut'); m.lend('attack2', 'overhead' if 0 else 'chop', slow=.62, cut=(0, 2.2)); m.lend('cast', 'cast'); m.lend('hit', 'flinch'); m.lend('death', 'fall_back'); m.lend('flee', 'sprint')
m.save(OUT)
