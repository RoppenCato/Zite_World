"""goblin_scavenger: squat, hunched under a sack of stolen things, a long nose, a patched red hood, a notched blade, somebody's best spoon at his belt.   goblin_scavenger.py out.glb"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gob import *; import gob
OUT = args()[0]
m = Man(S=.70, leg=.74, torso=.92, arm=1.12, shoulder=1.0, neck=.45, head=1.7, thick=1.22, hand=1.45)
J, S = m.J, m.S; H = J['Head']; Z = lambda x, y, z: H + V(x, y, z); SK, DK = 'goblin', '#4f9a4a'; S2, B = J['Spine2'], J['Spine']
m.bone('jaw', 'Head', Z(0, -.02, .03), Z(0, -.16, .0), .03); m.pair('ear', 'Head', Z(.13, .01, .15), Z(.40, .06, .24), .03); m.pair('lid', 'Head', Z(.06, -.1, .15)); m.bone('sack', 'Spine2', S2 + V(0, .14, .10), S2 + V(0, .30, -.12), .12); m.bone('tail', 'Head', Z(.03, .20, .28), Z(.05, .33, .08), .05); m.noskin |= {'lidL', 'lidR', 'tail'}
parts, th, _ = gob.head(m, SK, DK, brow=1.25, chin=1.15, er=.038, seed=1, tris=1500); parts += gob.ears(m, SK)
# ---- the hood with its long tip, patched
f = Field(H - .40, H + .55, .012); f.ell(Z(0, .035, .175), (.172, .165, .160)); f.chain([Z(0, .12, .26), Z(.02, .22, .27), Z(.05, .30, .18), Z(.05, .33, .08)], [.10, .07, .045, .022], .06); f.ell(Z(0, .02, -.03), (.20, .165, .09), .05); f.ell(Z(0, -.15, .115), (.135, .16, .165), .02, cut=True); [f.limb(Z(.10 * x, -.01, .150), Z(.30 * x, .02, .17), .040, .055, .01, cut=True) for x in (1, -1)]
hood = crisp(blob(f, 950, "red", 1), 60); q = hood.p - H; dye(hood, '#8f2f5a', ss(.02, -.05, q[:, 2]) * .5); spots(hood, '#ff6a4a', 3, 9, .35, .12, .5); ht = ss(.17, .25, q[:, 1]); parts.append((hood, m.share(hood, {'Head': 1 - ht, 'tail': ht}))); tt = tree(hood)
for o, d, w, h, c, tr in ((Z(-.6, -.35, .42), V(.6, .32, -.17), .105, .090, 'amber', 8), (Z(.55, .45, .42), V(-.55, -.42, -.22), .085, .095, 'turquoise', -14)): k, c_ = patch(tt, o, d, w, h, c, 'cream', tr); parts.append((k, 'Head'))
# ---- body and tunic
body = m.flesh(1650, SK, chest=.92, belly=1.12, arms=.92, legs=.9, muscle=.8, hunch=.8, vox=.0125); dye(body, '#d8d05a', ss(-.03, -.12, body.p[:, 1]) * ss(.1, 0, np.abs(body.p[:, 0])) * .5); parts.append((body, m.wear(body)))
f = Field(B - .45, B + .55, .0125); f.ell(B + V(0, -.012, .02), (.175, .150, .17)); f.ell(S2 + V(0, .012, .02), (.190, .150, .155), .06); f.chain([B + V(0, 0, -.05), J['Hips'] + V(0, 0, -.13)], [.165, .200], .05); f.halve(2, J['Hips'][2] - .13, 1)
for x in (1, -1): f.limb(J['LeftArm'] * [x, 1, 1] + V(-.04 * x, 0, 0), J['LeftArm'] * [x, 1, 1] + V(.10 * x, 0, -.004), .074, .078, .03)
f.push(lambda X, Y, Z_: .012 * np.sin(np.arctan2(Y, X) * 9) * ss(B[2] - .02, J['Hips'][2] - .12, Z_)); tun = crisp(blob(f, 1000, "#8a4a3c", 1), 55); q = tun.p; dye(tun, '#c07a3e', ss(B[2] - .04, B[2] + .28, q[:, 2]) * .85); dye(tun, 'amber', ss(.026, .008, np.abs(q[:, 2] - (J['Hips'][2] - .112))) * .8); WT = m.wear(tun, .03); parts.append((tun, WT)); tu = tree(tun)
k, c_ = patch(tu, *(ray(26, B[2] + .10)), .105, .095, 'violet', 'cream', 9); parts.append((k, np.repeat(near(WT, tun, c_)[:, None], len(k.p), 1)))
belt = band(tu, B[2] - .060, .050, .010, 'palewood', (0, 0), 22, (0, .008)); dye(belt, 'leather', .5); parts.append((belt, follow(WT, tun, belt))); P, N = hit(tu, *ray(0, B[2] - .062)); parts.append((at(metal(box((.082, .026, .070), .012), 'bronze'), P + N * .012, aim(V(0, .0, 1))), 'Spine'))
sp = [at(turn([(.0, -.006), (.026, -.002), (.036, .008), (.034, .012), (.022, .004), (.0, .0)], 10, 'silver', (.78, 1.2)), (0, 0, -.165), (90, 0, 0)), pipe([(0, 0, -.13), (0, .004, -.05), (0, 0, .03)], [.009, .0075, .013], 6, 5, 'silver', .6, (0, 1, 0))]; sp = fuse(sp); metal(sp, 'silver'); P, N = hit(tu, *ray(38, B[2] - .02)); sp = at(sp, P + N * .020 + V(0, 0, .005), R(0, 0, 38) @ R(0, 0, 0) @ R(0, 156, 0), 1.3); parts.append((sp, np.repeat(near(WT, tun, P)[:, None], len(sp.p), 1)))
# ---- the sack and what it holds: a candlestick, a long loaf, somebody's goblet
f = Field(S2 + V(-.3, -.05, -.42), S2 + V(.3, .5, .34), .013); f.ell(S2 + V(0, .240, -.09), (.180, .135, .175)); f.ell(S2 + V(-.05, .27, -.17), (.12, .11, .10), .05); f.limb(S2 + V(0, .20, .05), S2 + V(.0, .19, .15), .055, .042, .05); f.ell(S2 + V(0, .19, .185), (.080, .070, .035), .02); f.push(lambda X, Y, Z_: .007 * np.sin(np.arctan2(Y - S2[1] - .2, X) * 7) * ss(S2[2] - .02, S2[2] + .10, Z_)); sack = blob(f, 620, 'straw', 1); spots(sack, 'palewood', 2, 9, .4); W_ = 'sack'; parts.append((sack, W_)); ts = tree(sack)
k, _ = patch(ts, S2 + V(.4, 1.0, .0), V(-.38, -.75, -.07), .115, .105, 'turquoise', 'red', 10); parts.append((k, W_)); parts.append((at(turn([(.050, -.012), (.060, 0), (.050, .012)], 10, 'red', (1.02, 1.0)), S2 + V(0, .192, .125), (6, 0, 0)), W_))
cs = metal(turn([(.0, -.02), (.014, .0), (.012, .05), (.024, .06), (.012, .075), (.011, .11), (.036, .125), (.038, .135), (.018, .13)], 9, 'gold'), 'gold'); cd = turn([(.016, .12), (.015, .19), (.004, .195)], 8, 'cream'); parts.append((at(fuse([cs, cd]), S2 + V(-.105, .265, .035), aim(unit(V(-.62, .25, .72))), 1.35), W_)); lf = pipe([(0, 0, -.02), (.0, 0, .05), (.010, 0, .15)], [.036, .042, .026], 8, 9, '#f0a848'); dye(lf, '#fff0c0', ss(.3, .8, np.sin((lf.p[:, 2] + lf.p[:, 0] * .8) * 120)) * .8); parts.append((at(lf, S2 + V(.10, .275, .045), aim(unit(V(.62, .45, .68))), 1.25), W_))
strap = lock([S2 + V(.02, .19, .13), S2 + V(.13, .05, .175), S2 + V(.125, -.135, .08), S2 + V(-.02, -.165, -.05), S2 + V(-.165, -.095, -.17)], [.024] * 5, [.010] * 5, lambda p: p - (S2 + V(0, .02, .0)), 'leather', None, 9, .1, 6); parts.append((strap, m.wear(strap)))
# ---- rags, the notched blade, hands and feet
for w, b in ((1.0, 'LeftForeArm'), (1.0, 'RightForeArm'), (1.12, 'LeftLeg'), (1.12, 'RightLeg')): e = m.tip[b]; p_ = lerp(m.head[b], e, .70 if 'Fore' in b else .62); parts.append((at(turn([(.050 * w, -.05), (.060 * w, -.02), (.056 * w, 0), (.064 * w, .025), (.052 * w, .05)], 9, 'linen'), p_, aim(e - m.head[b]) if 'Fore' in b else (0, 0, 0)), b))
bl_ = blade([(.07, -.030, .034, .011), (.20, -.034, .046, .011), (.235, -.034, .024, .010), (.27, -.036, .054, .010), (.42, -.032, .066, .009), (.53, .0, .048, .007), (.62, .044, .047, .002)], sharp=.3, steel='iron'); spots(bl_, '#e0763e', 5, 14, .45); grip = [pipe([(0, 0, -.09), (0, 0, .07)], .020, 7, 4, 'leather'), metal(box((.16, .040, .032), .009, at_=(.005, 0, .075)), 'bronze'), metal(ball((0, 0, -.10), .030, n=8, m=6), 'bronze')]; parts.append((m.hold(fuse([bl_, *grip]), 'Right', k=1.12), 'RightHand'))
for s in ('Left', 'Right'): parts.append((m.hand(s, SK, True, 3, 1.0, '#5a4a6a', 380), s + 'Hand')); F_ = m.foot(s, SK, 1.25, 3, '#5a4a6a', 340); parts.append((F_, m.weigh(F_.p, [s + 'Foot', s + 'ToeBase'], .012)))
m.one(parts, reach=.10)
# ================================================================ movements
def life(k=1.0, turns=1, bounce=5, ears=0, lid=0, jaw=0):
    def f(u, p, s):
        p.lift('earL', 8 * S_(u * turns) * k + ears); p.lift('earR', 8 * S_(u * turns, .1) * k + ears); p.rot('sack', bounce * S_(u * turns, .2) * k, 0, bounce * .5 * S_(u * turns, .45)); p.rot('tail', bounce * 1.6 * S_(u * turns, .1)); b = 60 * (bump(u, .30, .32, .35) + bump(u, .77, .79, .82)) if k == 1 and turns == 1 else 0; p.rot('lidL', lid + b); p.rot('lidR', lid + b); p.rot('jaw', jaw + (3 + 3 * S_(u * 2) if k == 1 else 0))
    return f
S_ = lambda u, a=0: math.sin(TAU * (u + a)); N_ = dict(crouch=.055, wide=.03, lean={'Spine1': 14, 'Spine2': 12, 'Neck': -16, 'Head': -10}, out=6); m.nature = dict(N_, also=life())
def idle(u, p, s): life()(u, p, s); g = key(u, (0, 0), (.40, 0), (.47, 1), (.60, 1), (.66, -.9), (.80, -.9), (.88, 0), (1, 0)); p.rot('Head', 0, 26 * g, 5 * g); p.rot('Neck', 0, 14 * g); p.lift('earL', 10 * abs(g))
m.lend('idle', 'ready', also=idle); m.lend('walk', 'sneak_walk', slow=.8, also=life(1.01, 1, 7)); m.lend('run', 'run', slow=.85, also=life(1.2, 1, 9)); blow = lambda a: (lambda u, p, s: (life(1.2, 1, 6, 10 * bump(u, 0, .3, .7), 8, 20 * bump(u, .15, .4, .8))(u, p, s)))
m.lend('attack', 'cut', also=blow(1)); m.lend('attack2', 'heavy', also=blow(1)); m.lend('cast', 'cast', also=life(1.2, 1, 6, 12, 0, 24)); m.lend('hit', 'flinch', also=life(1.2, 1, 10, -20, 40, 20)); m.lend('death', 'fall_back', also=lambda u, p, s: (life(1.2, 1, 6 * (1 - u), -14 * u, 78 * key(u, (0, 0), (.4, .3), (.7, 1), (1, 1)), 22 * bump(u, 0, .3, 1) + 10 * u)(u, p, s), (lambda a: (p.move('sack', .30 * a, -.20 * a, .10 * a), p.rot('sack', 0, 0, 30 * a)))(key(u, (0, 0), (.30, 0), (.52, 1), (1, 1)))))
settle(m, 'death', 'Hips', .10, only=lambda u: u > .52)
def flee(u, p, s):      # both arms up and waving, looking back over his shoulder
    life(1.3, 1, 16, 22, -10, 30)(u, p, s); G, P = fk(p); c = P['Spine2']; w = S_(u)
    for sd, ch in ((1, LA), (-1, RA)): reach(p, ch, c + V(sd * (.27 + .05 * w * sd), -.06 + .12 * w * sd, .40 + .10 * S_(u * 2, .1 * sd)), ypr(0, 0, -sd * 62) @ G['Spine2'], (sd, .4, -.6))
    p.rot('Head', 4, 34, 8); p.rot('Neck', 0, 14)
m.lend('flee', 'sprint', also=flee, lean={'Spine1': 4, 'Spine2': 4, 'Neck': -6, 'Head': -4})
for c in ('attack', 'attack2'): when(m, c, 'RightHand', m.hold(ball((0, 0, .5), .001), 'Right', k=1.12).p[0])
for q in ('heavy', 'attack1', 'attack2', 'thrust', 'cut_back'):
    if 'try' in args(): m.lend('t_' + q, q); when(m, 't_' + q, 'RightHand', m.hold(ball((0, 0, .5), .001), 'Right', k=1.12).p[0])
m.save(OUT)
