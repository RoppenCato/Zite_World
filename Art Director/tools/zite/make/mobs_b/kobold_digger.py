"""kobold_digger, Copperdig Mines: a hound-nosed little miner under a copper pot with a candle on it, a pick as long as he is, crystals and candles in the basket on his back; a third candle on the tip of his tail, to see behind him. About 1.35 m."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kobold import *
OUT = args()[0]; k = Kobold(); m, J, Z, HD = k.m, k.J, k.Z, k.HD; TE, TE2, DK = '#1f8fa0', '#56d0c8', '#8f4a52'; sp2, B, HP = J['Spine2'], J['Spine'], J['Hips']
# ---- where the flames sit (their bones first)
HT = Z(.030, -.070, .330); k.flame('flameH', 'Head', HT + V(.012, -.012, .112), .115); k.flame('flameT', 'tail4', k.T[-1] + V(0, 0, .128), .105)
BK = sp2 + V(0, .235, .02); BR = R(-10, 0, 0); on = lambda a, r=.150, z=.150: BK + BR @ V(math.sin(math.radians(a)) * r, -math.cos(math.radians(a)) * r * .82, z); k.flame('flameB', 'Spine2', on(118) + V(0, .0, .120), .095); k.flame('flameC', 'Spine2', on(158) + V(0, 0, .070), .080)
k.head(1180, grin=.6, lids_=(.10, .44)); k.ears(); k.tail(); k.body(1350, belly=1.25, arms=1.0, neck=1.5)
# ---- the pot: beaten copper, a rim rolled up, a dent, a handle left on
pot = turn([(.176, -.012), (.188, -.004), (.186, .008), (.160, .012), (.156, .050), (.140, .092), (.098, .124), (.0, .136)], 16, 'copper', (1, 1.02), bump=lambda a, z: .018 * np.sin(a * 3 + 1) * (z > .02)); metal(pot, 'copper', k=.55); dye(pot, 'verdigris', np.exp(-((pot.p[:, 2] - .016) / .012) ** 2) * .55); pot = at(pot, Z(0, .018, .205), R(-7, 5, 0)); hdl = metal(lock([Z(-.160, .02, .212), Z(-.225, .03, .236), Z(-.290, .045, .222), Z(-.330, .05, .195)], [.040, .030, .030, .044], [.012, .012, .012, .014], (0, 0, 1), 'copper', None, 6, .1, 6), 'copper'); riv = [metal(ball(Z(.170 * math.sin(a), .018 - .172 * math.cos(a), .236 + .02 * math.cos(a)), .011, 'gold', 6, 4), 'gold') for a in (.9, 1.7, -.7, 2.6, -2.2)]
k.parts += [(pot, 'Head'), (hdl, 'Head'), *[(r, 'Head') for r in riv]]; hc = candle(.105, .038, 2, tris=210, puddle=1.35, drips=5, lean=(.012, -.012)); k.parts.append((at(hc, HT), 'Head')); run_ = [pipe([HT + V(x, -.03, .0), HT + V(x * 1.7, -.085, -.038), HT + V(x * 1.9, -.105, -.080 - l)], [.013, .012, .016], 6, 4, WAX) for x, l in ((.012, .02), (-.028, .0))]; k.parts += [(q, 'Head') for q in run_]
# ---- a mine-worker's breeches, one strap, a patch, pockets
f = Field(HP - V(.42, .30, HP[2] - .10), HP + V(.42, .30, .34), .0125); f.ell(HP + V(0, .006, .005), (.180, .148, .125)); f.ell(B + V(0, -.028, .005), (.150, .142, .10), .06)
for s in ('Left', 'Right'): A_, K_ = J[s + 'UpLeg'], J[s + 'Leg']; f.limb(A_ + V(0, 0, -.02), lerp(A_, K_, 1.08), .098, .090, .05)
f.halve(2, J['LeftLeg'][2] - .035, 1); br = crisp(blob(f, 900, TE, 1), 58); q = br.p; dye(br, TE2, ss(J['LeftLeg'][2] + .035, J['LeftLeg'][2] - .01, q[:, 2]) * .85); dye(br, '#176a8a', ss(HP[2] + .02, HP[2] - .10, q[:, 2]) * ss(.09, .02, np.abs(q[:, 0])) * .7); dye(br, '#176a8a', (np.abs(q[:, 0]) < .012) * (q[:, 1] < 0) * .7); k.parts.append((br, lambda: m.wear(br, .03)))
pat = lay(br, slab([(-.042, -.036), (.040, -.042), (.044, .034), (-.036, .040)], .006, .002, '#ff9a4a') if 0 else fan_([(-.045, -.038), (0, -.044), (.042, -.040), (.046, .034), (0, .040), (-.040, .038)], '#ff9a4a', 1, 2), J['LeftUpLeg'] + V(.03, -.08, -.10), (.25, -1, 0), lift=.006, roll=8); pat and k.parts.append((pat, lambda: k.of(br)[:, pat.root]))
belt = at(rope([(.168 * math.cos(a), .142 * math.sin(a), .006 * math.sin(3 * a)) for a in np.linspace(0, TAU, 15)], .020, 'rope', 6), B + V(0, -.012, .030)); k.parts.append((belt, 'Spine'))
stp = lock([B + V(.115, -.135, .03), sp2 + V(.100, -.150, -.05), sp2 + V(.085, -.108, .10), sp2 + V(.085, .010, .165), sp2 + V(.06, .115, .10)], [.044] * 5, [.012] * 5, lambda p: p - (sp2 + V(0, 0, -.03)), 'leather', None, 9, .1, 6); stq = mirror(stp); k.parts += [(stp, lambda: m.wear(stp)), (stq, lambda: m.wear(stq))]; k.parts += [(metal(ball(B + V(x, -.158, .05), .020, 'gold', 7, 5), 'gold'), 'Spine') for x in (.112, -.112)]
# ---- the basket: wicker, full of the mountain's light
def weave(a, z): return .030 * np.sign(np.sin(a * 9 + np.floor(z * 26) * math.pi)) * (np.abs(z) < .145)
bas = turn([(.0, -.170), (.095, -.170), (.112, -.150), (.128, -.05), (.146, .06), (.156, .142), (.172, .150), (.172, .172), (.146, .174), (.132, .120), (.0, .100)], 18, '#e0a45a', (1, .84), bump=weave); dye(bas, '#a8602e', (np.sin(bas.p[:, 2] * 82) > .2) * (np.abs(bas.p[:, 2]) < .145) * .6); dye(bas, '#ffd890', ss(.140, .155, bas.p[:, 2]) * .7); k.parts.append((at(bas, BK, BR), 'Spine2'))
for (x, y, h, r_, c, t) in ((.035, .0, .30, .050, 'pink', (14, 16, 0)), (-.050, .030, .25, .044, 'cyan', (-6, -20, 30)), (-.030, -.045, .19, .036, 'magenta', (18, -10, 60)), (.075, .045, .19, .036, 'sky', (-16, 30, 10))): g_ = gem(h, r_, 6, c, seed=int(h * 100)); k.parts.append((at(g_, BK + BR @ V(x, y, .085), BR @ R(*t)), 'Spine2'))
k.parts += [(at(candle(.110, .032, 7, tris=150), on(118) - V(0, 0, .0)), 'Spine2'), (at(candle(.062, .034, 8, tris=130), on(158)), 'Spine2')]
k.parts += [(at(rope([(r_ * math.cos(a), r_ * .84 * math.sin(a), z) for a in np.linspace(0, TAU, 13)], .013, '#ffd48a', 5), BK, BR), 'Spine2') for r_, z in ((.128, -.095), (.150, .035))]
rl = at(turn([(.0, -.13), (.050, -.13), (.055, -.11), (.055, .11), (.050, .13), (.0, .13)], 10, '#ffcf7a'), BK + BR @ V(0, .060, -.205), R(0, 90, 0)); dye(rl, '#e8703a', (np.abs(np.abs(rl.p[:, 0]) - .075) < .012).astype(float)); k.parts.append((rl, 'Spine2'))
# ---- a kerchief
nk = J['Neck'] + V(0, .01, .0); sc = pipe([nk + V(.112 * math.cos(a), .100 * math.sin(a) - .012, -.018 + .022 * math.sin(a)) for a in np.linspace(0, TAU, 13)], .030, 7, 14, '#ff6f4a', ends=(None, None)); tri = leaf(.165, .20, '#ff6f4a', .12, .2, 4, '#ffb04a', .30, 0, .012); k.parts += [(sc, 'Neck'), (hang(tri, nk + V(0, -.095, -.015), (0, -.30, -1), (0, -1, .3)), 'Spine2')]
k.limbs()
k.fur(40, .11, lambda P_, N_: ss(J['Neck'][2] - .06, J['Neck'][2] + .02, P_[:, 2]) * 0 + (np.abs(P_[:, 0]) > J['LeftForeArm'][0] - .02) * ss(-.3, .3, N_[:, 1] + N_[:, 2] * .3) + ss(J['LeftArm'][0] - .05, J['LeftArm'][0], np.abs(P_[:, 0])) * ss(.0, .6, N_[:, 2]) * .6, 3)
k.fur(26, .10, lambda P_, N_: ss(.050, .085, np.abs(P_[:, 0])) * ss(-.09, -.02, P_[:, 1]) * ss(.10, .04, P_[:, 2] - HD[2]) * ss(-.03, .01, P_[:, 2] - HD[2]), 5, k.hd, lambda P_, N_: np.stack([np.sign(P_[:, 0]) * .5, np.full(len(P_), .6), np.full(len(P_), -.5)], 1), k.CREAM, '#fff6e0')
# ---- the pick: a crooked shaft, a great head of iron with bright points, tied on with a red rag
sh = pipe([(0, 0, -.40), (.008, 0, -.15), (-.006, 0, .10), (.004, 0, .34), (0, 0, .50)], [.026, .021, .021, .023, .027], 7, 9, 'wood', ends=('round', 'round')); streaks(sh, 'palewood', 2, 2, 12, .4); hd_ = [pipe([(-.02 * x, 0, .425), (.10 * x, 0, .432), (.215 * x, 0, .400), (.310 * x, 0, .330)], [.046, .041, .031, .006], 6, 7, 'iron', (1, .72), (0, 1, 0), ends=('flat', 'tip')) for x in (1, -1)]; col_ = turn([(.0, .375), (.040, .375), (.046, .39), (.046, .465), (.040, .48), (0, .48)], 8, 'copper'); hd_ = [metal(h_, 'steel') for h_ in hd_]; [dye(h_, 'white', ss(.20, .29, np.abs(h_.p[:, 0])) * .6) for h_ in hd_]; rg = [ball((0, 0, .355), (.036, .036, .022), '#ff6f4a', 8, 5)]
pk = fuse([sh, *hd_, metal(col_, 'copper'), *rg]); k.parts.append((m.hold(pk, 'Right', slide=-.03), 'RightHand')); k.close()
# ------------------------------------------------------------ movements
from many import reach_to
hz = m.hold(ball((0, 0, 1), .001), 'Right').p.mean(0) - m.hold(ball((0, 0, 0), .001), 'Right').p.mean(0)
def shouldered(p, s=0.0, by=(-.05, -.225, -.085), way=(-.42, .62, .62)):
    """the pick over his right shoulder, as one goes home from work"""
    G, P = where(m, p); g = G['Spine2']; reach_to(m, p, ['RightArm', 'RightForeArm'], P['RightArm'] + g @ V(*by), g @ V(-.8, .25, -.8), (G['RightShoulder'], P['RightShoulder'])); G, P = where(m, p); f = unit(P['RightHand'] - P['RightForeArm']); w = unit(V(*way) + V(0, 0, .05 * s)); p.R['RightHand'] = G['RightForeArm'].T @ frame2(w, f) @ frame2(hz, V(-1, 0, 0)).T
m.nature = dict(crouch=.065, wide=.035, out=6, lean={'Hips': 6, 'Spine1': 9, 'Spine2': 12, 'Neck': -8, 'Head': -14})
def idle_(u, p, s):
    """he looks about; at two thirds the tail comes round his side and he sees his own candle"""
    g = bump(u, .10, .18, .34); t = bump(u, .46, .60, .90); p.rot('Head', 3 * g + 8 * t, 30 * g - 40 * t, -5 * g + 8 * t); p.rot('Neck', 0, -12 * t); shouldered(p, S_(u * 2)); [p.rot('tail%d' % i, 0, 40 * t) for i in (1, 2, 3)]; p.rot('jaw', 7 * bump(u, .56, .62, .84)); p.rot('earL', 0, 0, -16 * bump(u, .20, .23, .30)); n_ = bump(u, .70, .72, .74) + bump(u, .74, .76, .78); p.rot('Head', -5 * n_)
m.lend('idle', 'idle', slow=.60, out=12, also=k.life(.8, 2, 6, more=idle_)); m.lend('walk', 'walk', slow=.92, also=k.life(1.5, 1, 5, wind=14, more=lambda u, p, s: (shouldered(p, 2 * S_(u * 2)), p.rot('Head', 0, 0, 5 * S_(u))))); m.lend('run', 'run', slow=.80, also=k.life(2.0, 1, 10, wind=42, jaw=6))
chained(m, 'attack', [('mine', .40, .66, .28), ('mine', .66, .84, .16), ('mine', .84, 1.00, .25), ('ready_2h', 0, 0, .30)], .06, also=k.life(1.2, 1, 6, jaw=8))
chained(m, 'attack2', [('swing_2h_a', .0, .22, .36), ('swing_2h_a', .22, .36, .14), ('swing_2h_a', .36, 1.06, .60)], .05, also=k.life(1.4, 1, 6, jaw=8))
def dig_(u, p, s): sh_ = bump(u, .24, .30, .37); p.rot('Hips', 2 * math.sin(s * 40) * sh_, 3 * math.sin(s * 33) * sh_); p.rot('Head', -8 * sh_ - 14 * bump(u, .42, .50, .75)); p.rot('jaw', 14 * bump(u, .38, .47, .8))
chained(m, 'rubble', [('mine', .40, .66, .22), ('mine', .66, .84, .16), ('mine', .84, .86, .34), ('sweep_low', .40, .62, .24), ('sweep_low', .62, 1.30, .90)], .08, also=k.life(1.4, 2, 8, more=dig_))
m.lend('cast', 'cheer', also=k.life(1.6, 2, 10, jaw=12)); m.lend('hit', 'flinch', also=k.life(2.2, 1, 16, jaw=16))
def dead(u, p, s): p.rot('tail1', 10 * u); p.rot('jaw', 12 * u); p.rot('earL', 0, 0, 20 * u); p.rot('earR', 0, 0, -20 * u)
m.lend('death', 'fall_dead', also=lambda u, p, s: k.life(1 - u, 1, 0, more=dead)(u, p, s)); m.ground('death', 'Hips', only=lambda u: u > .40); m.save(OUT)
