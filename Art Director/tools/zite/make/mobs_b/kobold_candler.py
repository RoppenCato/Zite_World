"""kobold_candler, Copperdig Mines: the kobolds' old man of the candles. His hat is one great candle that has run down over his brow and shoulders for years, his staff a wheel of candles hung with wax; a moth that loves him goes round his flame. About 1.35 m, the hat above that."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kobold import *
OUT = args()[0]; k = Kobold(S=.76, FUR='#c4907c', CREAM='#fff0d4', DARK='#7a4478', leg=.60, torso=.98); m, J, Z, HD = k.m, k.J, k.Z, k.HD; PL, PL2, VI, MG = '#6a35a8', '#9a5ae0', '#472a86', '#e05adf'; sp2, B, HP = J['Spine2'], J['Spine'], J['Hips']
# ---- bones: the hat's flame, the wheel's flames, the moth, the robe's hem
HT = Z(.034, .075, .625); k.flame('flameH', 'Head', HT + V(.004, -.004, .008), .165); k.flame('flameT', 'tail4', k.T[-1] + V(0, 0, .108), .095)
probe = lambda p: m.hold(ball(p, .001), 'Right').p.mean(0); WZ = .66; ang = [0, 72, 144, 216, 288]; WP = [(math.cos(math.radians(a)) * .150, math.sin(math.radians(a)) * .150, WZ + .030) for a in ang]; WH = [.10, .075, .12, .085, .065]
hx_ = m.hold(ball((0, 0, 1), .001), 'Right').p.mean(0) - probe((0, 0, 0))      # the staff's own way up, as it lies in the fist
MS = np.stack([probe((1, 0, 0)) - probe((0, 0, 0)), probe((0, 1, 0)) - probe((0, 0, 0)), hx_], 1)
for i, (q, h) in enumerate(zip(WP, WH)): k.flame('flame%d' % i, 'RightHand', probe(V(*q) + V(0, 0, h + .008)), .085)
k.flame('flameM', 'RightHand', probe((0, 0, WZ + .235)), .135)
MO = HT + V(0, 0, .13); m.bone('orbit', 'Head', MO, MO + V(0, 0, .02), .01); MP = MO + V(.17, 0, .01); m.bone('moth', 'orbit', MP, MP + V(0, -.05, 0), .01); [m.bone('mw' + s, 'moth', MP + V(.008 * x, 0, .006), MP + V(.09 * x, 0, .02), .01) for s, x in (('L', 1), ('R', -1))]
k.head(1050, snout=1.06, thin=.94, grin=.1, iris='amber', lids_=(.42, .50), er=.042, grey=.35, nose='#ff8fa8'); k.ears(L=.31, W=.145, out=(1.15, .85), tip='#7a4478'); k.tail(h=.115); k.body(760, belly=1.1, neck=1.4, legs=.66, calf=.80, hips=.9)
# ---- the hat: a candle as tall as his head, leaning, that has run over everything
f = Field(HD - .34, HD + V(.36, .36, .70), .0118); hat = [Z(0, .035, .235), Z(-.012, .050, .36), Z(.014, .060, .48), HT]; f.ell(Z(0, .030, .205), (.158, .160, .085)); f.chain(hat, [.130, .098, .080, .072], .05); f.ell(HT + V(0, 0, .030), (.050, .050, .032), .015, cut=True); g = rng(3)
for i in range(13):      # what ran down: over the brow short, at the sides and behind long
    a = i / 13 * TAU + .22; d = V(math.sin(a), -math.cos(a), 0); fr = max(0, -d[1]); l = (.075 if fr > .55 else .16 + .09 * g.rand()) * (.8 + .5 * (i % 2)); o = Z(d[0] * .150, .030 + d[1] * .152, .205); f.chain([Z(d[0] * .095, .045 + d[1] * .095, .33 + .10 * g.rand()), o + V(0, 0, .035), o + d * .008 - V(0, 0, l * .6), o + d * .006 - V(0, 0, l)], [.018, .024, .019, .026], .022)
f.ell(Z(0, -.20, .13), (.115, .11, .068), .015, cut=True); [f.limb(Z(.10 * x, .035, .20), Z(.20 * x, .05, .06), .024, .05, .015, cut=True) for x in (1, -1)]; ht = blob(f, 940, WAX); q = ht.p - HD; dye(ht, WAX2, ss(.42, .66, q[:, 2]) * .75 + ss(.12, .02, q[:, 2]) * .25); dye(ht, '#ff9a4a', ss(.60, .68, q[:, 2]) * .5); ht.a[:] = 1 - ss(.44, .66, q[:, 2]) * .42; k.parts.append((ht, 'Head'))
# ---- robe: plum cloth in a bell to the shins, its hem dipped in wax; a mantle of wax on the shoulders
f = Field(HP - V(.46, .42, HP[2] - .03), sp2 + V(.46, .40, .32), .0135); f.ell(sp2 + V(0, .012, .02), (.158, .130, .150)); f.ell(B + V(0, -.02, .02), (.150, .138, .13), .06); f.chain([B + V(0, -.01, -.02), HP + V(0, -.012, -.05), V(0, -.022, .185), V(0, -.022, .105)], [.140, .178, .225, .248], .06)
for x in (1, -1): f.limb(J['LeftArm'] * [x, 1, 1] + V(-.05 * x, .01, .01), J['LeftArm'] * [x, 1, 1] + V(.06 * x, .005, -.004), .070, .068, .04)
f.halve(2, .095, 1); f.push(lambda X, Y, Z_: .013 * np.sin(np.arctan2(X, Y) * 9 + 1) * ss(HP[2], .16, Z_)); rb = crisp(blob(f, 920, PL, 1), 62); q = rb.p; dye(rb, PL2, ss(.10, .5, np.sin(np.arctan2(q[:, 0], q[:, 1]) * 9 + 1)) * ss(HP[2], .16, q[:, 2]) * .5); dye(rb, VI, ss(-.1, -.9, np.sin(np.arctan2(q[:, 0], q[:, 1]) * 9 + 1)) * ss(HP[2], .2, q[:, 2]) * .6); hem = .185 + .045 * np.sin(np.arctan2(q[:, 0], q[:, 1]) * 5) + .02 * np.sin(np.arctan2(q[:, 0], q[:, 1]) * 13); dye(rb, WAX, ss(.012, -.008, q[:, 2] - hem) * .95); dye(rb, WAX2, ss(.014, .0, np.abs(q[:, 2] - hem - .02)) * .7)
def skirt_w(s):
    z = s.p[:, 2]; t = ss(HP[2] + .02, .14, z); W = m.wear(s, .035); sd = ss(-.10, .10, s.p[:, 0]); L = m.share(s, {'Hips': 1 - t * .90 + 1e-6, 'LeftUpLeg': t * .62 * sd + 1e-6, 'LeftLeg': t * .28 * sd + 1e-6, 'RightUpLeg': t * .62 * (1 - sd) + 1e-6, 'RightLeg': t * .28 * (1 - sd) + 1e-6}); c = ss(HP[2] + .09, HP[2] + .02, z); return m.smooth(s, W * (1 - c) + L * c, 3)
k.parts.append((rb, lambda: skirt_w(rb)))
runes_ = [(lay(rb, sign(i, .075, .16, '#ffd84a', .16), V(x, -.2, z), (x * 1.2, -1, .1), lift=.006), rb) for i, x, z in ((3, .0, .375), (7, .105, .335), (5, -.105, .335))]
for s_, _ in runes_:
    if s_ is not None: k.parts.append((s_, (lambda s_: lambda: k.of(rb)[:, s_.root])(s_)))
f = Field(sp2 - V(.36, .34, .22), sp2 + V(.36, .34, .30), .0125); f.ell(sp2 + V(0, .02, .125), (.178, .150, .060)); [f.limb(J['LeftArm'] * [x, 1, 1] + V(-.05 * x, .01, .035), J['LeftArm'] * [x, 1, 1] + V(.05 * x, .005, .02), .062, .052, .05) for x in (1, -1)]
for i in range(15):
    a = i / 15 * TAU + .1; d = V(math.sin(a) * 1.18, -math.cos(a) * .98, 0); l = (.05 + .11 * g.rand()) * (1.25 if i % 3 == 0 else .8); o = sp2 + V(0, .02, .105) + d * .158; f.chain([o, o + d * .014 - V(0, 0, l * .6), o + d * .010 - V(0, 0, l)], [.026, .020, .028], .024)
f.ell(sp2 + V(0, .0, .26), (.095, .095, .11), .02, cut=True); mt = blob(f, 700, WAX); dye(mt, WAX2, ss(sp2[2] + .02, sp2[2] - .08, mt.p[:, 2]) * .45); k.parts.append((mt, lambda: m.wear(mt, .03)))
sash = at(rope([(.160 * math.cos(a), .148 * math.sin(a) - .012, .005 * math.sin(4 * a)) for a in np.linspace(0, TAU, 15)], .020, 'gold', 6), B + V(0, .0, .0)); k.parts.append((sash, 'Spine')); wk = [at(candle(l, .018, i + 3, col=c, tris=70, puddle=0, drips=2), B + V(x, y, -.030), R(180, 0, 0)) for i, (x, y, l, c) in enumerate(((.105, -.125, .115, '#ff8fc0'), (.150, -.075, .095, '#6fe0d8'), (.055, -.150, .090, '#ffc65a')))]; k.parts += [(w, 'Hips') for w in wk]      # candles for sale, hung on his belt by the wick
# sleeves, wide at the wrist
for s, x in (('Left', 1), ('Right', -1)):
    A_, E_, H_ = J[s + 'Arm'], J[s + 'ForeArm'], J[s + 'Hand']; sl = pipe([lerp(A_, E_, .15), lerp(A_, E_, .75), lerp(E_, H_, .10), lerp(E_, H_, .55) - V(0, 0, .012), lerp(E_, H_, .86) - V(0, 0, .030)], [.062, .058, .062, .078, .098], 9, 8, PL, ends=('flat', None)); inn = copy(sl); inn.p = inn.p - inn.normals() * .010; inn.f = inn.f[:, ::-1]; inn.n = None; t_ = np.abs(sl.p[:, 0]); lx = np.abs(lerp(E_, H_, .86)[0]); dye(sl, WAX, ss(lx - .055, lx - .035, t_)); dye(sl, WAX2, ss(.012, .0, np.abs(t_ - lx + .055)) * .8); dye(inn, VI, 1.0); su = fuse([sl, inn]); k.parts.append((su, (lambda su: lambda: m.wear(su, .02))(su)))
# ---- beard and moustache, long and singed at the ends
for x, y, l, wd, c in ((.0, -.12, .30, .070, k.CREAM), (.045, -.09, .22, .05, '#ffe0c0'), (-.045, -.09, .24, .05, '#ffe0c0')): b_ = lock([Z(x, y, .020), Z(x * 1.2, y - .045, -.05), Z(x * .9 + .015, y - .04, -.05 - l * .5), Z(x * .6 - .01, y - .005, .02 - l)], [.045, wd, wd * .75, .012], [.030, .028, .022, .008], (0, -1, 0), c, '#ffb04a', 6, .3, 6); k.parts.append((b_, 'jaw'))
k.parts += [(lock([Z(.022 * x, -.300, .060), Z(.075 * x, -.300, .040), Z(.120 * x, -.255, -.040), Z(.110 * x, -.245, -.150)], [.018, .028, .022, .006], [.014, .016, .012, .005], (0, -1, .2), k.CREAM, '#ffb04a', 7, .3, 5), 'Head') for x in (1, -1)]
# ---- the staff
st = pipe([(0, 0, -.52), (.018, .006, -.30), (-.010, 0, -.05), (.010, -.008, .22), (-.012, .004, .45), (0, 0, WZ)], [.022, .026, .024, .027, .025, .036], 7, 16, 'barkviolet'); streaks(st, '#c79ae0', 2, 2, 11, .4, .1, .7); T_ = np.linspace(0, TAU, 21); wh = pipe([(.150 * math.cos(a), .150 * math.sin(a), WZ + .010) for a in T_], .021, 6, 20, 'wood', ends=(None, None)); sp_ = [pipe([(0, 0, WZ - .02), (.080 * math.cos(math.radians(a)), .080 * math.sin(math.radians(a)), WZ - .035), (.150 * math.cos(math.radians(a)), .150 * math.sin(math.radians(a)), WZ + .010)], [.020, .016, .017], 5, 4, 'barkviolet') for a in ang]
wax_ = [at(candle(h, .028, i + 11, tris=84, drips=3, puddle=1.2), q) for i, (q, h) in enumerate(zip(WP, WH))] + [at(candle(.205, .040, 20, tris=170, drips=5, puddle=1.3), (0, 0, WZ + .028))]; ic = []
for i, a in enumerate(np.arange(0, 360, 40)): r = math.radians(a + 8); l = (.10, .05, .14, .07)[i % 4]; o = V(.150 * math.cos(r), .150 * math.sin(r), WZ - .004); ic.append(horn([o + V(0, 0, .014), o - V(0, 0, l * .5), o - V(0, 0, l)], .017, 5, WAX, 3, .12))
staff = fuse([st, wh, *sp_, *wax_, *ic]); k.parts.append((m.hold(staff, 'Right'), 'RightHand'))
# ---- the moth
mb = pipe([MP + V(0, .034, -.006), MP + V(0, .0, 0), MP + V(0, -.030, .008)], [.007, .013, .010], 6, 4, '#c7a2ff'); an = [pipe([MP + V(.004 * x, -.036, .012), MP + V(.018 * x, -.060, .030)], [.003, .004], 4, 2, 'white') for x in (1, -1)]; k.parts += [(mb, 'moth')] + [(a, 'moth') for a in an]
for s, x in (('L', 1), ('R', -1)):
    w1 = leaf(.098, .080, '#fff2ff', .08, .1, 4, '#ff9ae0', .72, 0, .003); w2 = leaf(.066, .058, '#ffd9f6', .05, .1, 3, '#c78aff', .66, 0, .003); w = fuse([hang(w1, MP + V(.006 * x, -.006, .008), (x, -.55, .15), (0, 0, 1)), hang(w2, MP + V(.006 * x, .010, .006), (x, .65, .05), (0, 0, 1)), ball(MP + V(.058 * x, -.036, .020), (.012, .012, .006), '#7a3fd0', 6, 4)]); w.a[:] = .55; k.parts.append((w, 'mw' + s))
k.limbs(long=1.30, size=1.05); k.fur(20, .10, lambda P_, N_: ss(.050, .085, np.abs(P_[:, 0])) * ss(-.09, -.02, P_[:, 1]) * ss(.10, .04, P_[:, 2] - HD[2]) * ss(-.03, .01, P_[:, 2] - HD[2]), 5, k.hd, lambda P_, N_: np.stack([np.sign(P_[:, 0]) * .5, np.full(len(P_), .6), np.full(len(P_), -.5)], 1), k.CREAM, '#fff6e0')
k.close()
# ------------------------------------------------------------ movements
m.nature = dict(crouch=.045, wide=.015, out=8, lean={'Hips': 4, 'Spine1': 8, 'Spine2': 13, 'Neck': -8, 'Head': -13})
def mothy(turns=1, wide=0.0, more=None, gone=False):
    def f(u, p, s): p.rot('orbit', 0, 360 * turns * u); p.move('moth', wide, 0, .025 * S_(u * turns * 3) + .015); w = 52 * S_(u * max(1, round(turns * 9))); p.lift('mwL', 12 + w); p.lift('mwR', 12 + w); p.rot('moth', -10); more and more(u, p, s)
    return f
def staff_up(p, k_=1.0):
    """the staff stands nearly upright, whatever the wrist does"""
    G, _ = where(m, p); up_ = G['RightHand'] @ hx_; w = unit(lerp(up_, V(-.30, -.04, 1), k_)); p.R['RightHand'] = p.R.get('RightHand', np.eye(3)) @ (G['RightHand'].T @ least(up_, w) @ G['RightHand'])
def idle_(u, p, s):
    """he follows the moth with his nose, nods off for a moment, starts"""
    g = bump(u, .08, .20, .40); d = key(u, (0, 0), (.52, 0), (.70, 1), (.735, 1), (.765, -.35), (.85, 0), (1, 0)); p.rot('Head', -10 * g + 20 * d, 26 * math.sin(TAU * u * 2) * g, 6 * g); p.rot('Neck', 10 * d); p.rot('Spine2', 5 * d); p.rot('jaw', 5 * max(d, 0)); staff_up(p, .8)
m.lend('idle', 'idle', slow=.62, out=15, also=k.life(.7, 2, 6, more=mothy(2, more=idle_))); m.lend('walk', 'walk', slow=1.0, less=.72, also=k.life(1.1, 1, 4, wind=12, more=mothy(1, more=lambda u, p, s: staff_up(p, .85)))); m.lend('run', 'run', slow=.86, less=.8, also=k.life(1.7, 1, 8, wind=36, jaw=5, more=mothy(1, .05, lambda u, p, s: staff_up(p, .5))))
chained(m, 'attack', [('cast_throw_staff', .0, .13, .32), ('cast_throw_staff', .13, .24, .13), ('cast_throw_staff', .24, .86, .50)], .05, also=k.life(1.2, 1, 6, jaw=10, more=mothy(1)))
chained(m, 'attack2', [('swing_2h_b', .0, .24, .34), ('swing_2h_b', .24, .38, .14), ('swing_2h_b', .38, 1.06, .56)], .05, also=k.life(1.2, 1, 6, jaw=10, more=mothy(1)))
m.lend('cast', 'cast_loop_staff', also=k.life(1.3, 1, 12, jaw=9, more=mothy(1, .05, lambda u, p, s: (staff_up(p, .55), p.rot('Head', -8 + 3 * S_(u * 3))))))
def waxy(u, p, s): p.rot('jaw', 14 * bump(u, .1, .42, .75)); p.rot('Head', -14 * bump(u, .0, .36, .46))
chained(m, 'wax_fire', [('cast_big', .0, .69, .72), ('cast_big', .69, .84, .16), ('cast_big', .84, 1.14, .40), ('cast_big', 1.14, 1.60, .52)], .05, also=k.life(1.6, 2, 12, more=mothy(3, .10, waxy)))
m.lend('hit', 'flinch', also=k.life(2.0, 1, 14, jaw=16, more=mothy(1, .08)))
def dead(u, p, s): p.rot('tail1', 10 * u); p.rot('jaw', 10 * u)
m.lend('death', 'fall_dead', also=lambda u, p, s: k.life(1 - u, 1, 0, more=mothy(2, .10, dead))(u, p, s)); m.ground('death', 'Hips', only=lambda u: u > .40); m.save(OUT)
