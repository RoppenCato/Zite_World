"""yeti: an egg of white shag as high as a hut's door and half again; a small blue face that would like to be friends, two honey horns, mittens somebody knitted for him (tied together with a string, so he won't lose them), and under it all the feet of a dancer: he goes on tiptoe.   yeti.py out.glb"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cold import *
OUT = args()[0]
m = Man(S=1.85, leg=.52, torso=1.06, arm=1.26, shoulder=1.40, hip=.95, neck=.30, head=1.25, thick=1.22, hand=1.7); J, S = m.J, m.S; g = rng(11); H = J['Head'] + V(0, -.40, .06); Z = lambda x, y, z: H + V(x, y, z)
BL, BL2, FU, LI = '#4f8ff0', '#9fd4ff', SNOW, '#b7a2f4'
hp, C0 = J['Hips'], V(0, -.02, 1.30)
m.bone('jaw', 'Head', Z(0, .10, -.04), Z(0, -.12, -.12), .05); m.pair('brow', 'Head', Z(.09, -.16, .17), Z(.18, -.14, .19), .03); m.bone('ball', 'Hips', V(0, .02, 1.22), V(0, .02, 1.5), .3); m.noskin |= {'ball', 'jaw', 'browL', 'browR'}
# ---- the egg, the arms, thin shins
def more(f, m):
    f.ell(C0 + V(0, 0, -.02), V(.80, .70, .74)); f.ell(C0 + V(0, .04, .52), V(.66, .58, .52), .25); f.ell(J['Head'] + V(0, .02, .12), V(.42, .42, .40), .18); [f.limb(J[s + 'Arm'] + V(-.10 * x, 0, -.02), lerp(J[s + 'ForeArm'], J[s + 'Hand'], .72), .24, .175, .14) for s, x in (('Left', 1), ('Right', -1))]
body = m.flesh(2300, FU, chest=1.0, belly=1.0, arms=1.6, fore=1.6, legs=.72, calf=.62, more=more, vox=.032); p = body.p; n = body.normals(); r_ = np.hypot(p[:, 0], p[:, 1]); leg = (p[:, 2] < .66) & (r_ < .60) & (n[:, 2] < .4); grade(body, [(.55, '#8f7be8'), (.95, LI), (1.55, '#e9e0ff'), (2.0, FU)], p[:, 2] + .10 * n[:, 2]); dye(body, ROSE, ss(-.1, -.8, n[:, 2]) * ss(.6, .8, p[:, 2]) * .45); dye(body, BL, leg * ss(.60, .50, p[:, 2])); W = m.smooth(body, m.weigh(body.p, None, .06), 3)
arm = ss(.72, .95, np.abs(p[:, 0]))
fl = lambda P_, N_: np.stack([N_[:, 0] * .35 * (np.abs(P_[:, 0]) < .8), N_[:, 1] * .35, np.full(len(P_), -1.0)], 1)
fur = fur_on(body, 330, lambda P_: .27 + .10 * ss(1.0, .7, P_[:, 2]), .185, fl, None, SNOW, lambda P_, N_: ss(.62, .72, P_[:, 2]) * (1.0 - .9 * ss(.24, .16, np.abs(P_[:, 0])) * (P_[:, 1] < -.2) * ss(1.86, 1.96, P_[:, 2])) * (.55 + .45 * ss(.4, -.2, N_[:, 2])), 5, .34, 2); t_ = noise(fur.p[:, 0] * 2.2, fur.p[:, 1] * 2.2, fur.p[:, 2] * 2.2); dye(fur, MINT, ss(.56, .68, t_) * .38); dye(fur, ROSE, ss(.42, .32, t_) * .42)
parts = [(body, W), (fur, W[:, fur.root])]
for i, a in enumerate(np.linspace(0, 360, 14)[:-1]): r = math.radians(a + 9 * (i % 2)); d = V(math.sin(r), -math.cos(r), 0); o = V(0, -.02, .82) + d * V(.60, .52, 0); s = icicle(o, V(d[0] * .15, d[1] * .15, -1), .30 + .10 * (i % 3), .050); parts.append((s, m.share(s, {'Hips': .75, ('Left' if d[0] > 0 else 'Right') + 'UpLeg': .25 * min(1, abs(d[0]) * 3)})))
# ---- the small blue face in its hood of fur
f = Field(H - V(.36, .34, .30), H + V(.36, .40, .42), .0165); f.ell(Z(0, .06, .06), V(.235, .20, .225)); [f.ell(Z(.105 * x, -.08, -.02), V(.105, .095, .085), .05) for x in (1, -1)]; f.ell(Z(0, -.150, .035), V(.058, .050, .040), .03); f.limb(Z(-.12, -.09, .155), Z(.12, -.09, .155), .050, .050, .05); [f.ell(Z(.092 * x, -.135, .088), V(.068, .055, .060), .015, cut=True) for x in (1, -1)]; f.halve(2, H[2] - .068, 1); head = blob(f, 760, BL); q = head.p - H; dye(head, BL2, ss(.02, -.05, q[:, 2]) * .55); [dye(head, '#ff8fc0', np.exp(-((q - V(.135 * x, -.14, -.015)) ** 2).sum(1) / .0022) * .85) for x in (1, -1)]; dye(head, '#2f56c8', np.exp(-((q - V(0, -.19, .05)) ** 2).sum(1) / .0016) * .9)
f = Field(H - V(.30, .32, .30), H + V(.30, .26, .06), .015); f.ell(Z(0, -.01, -.09), V(.185, .17, .085)); f.ell(Z(0, -.11, -.10), V(.125, .085, .062), .04); f.ell(Z(0, -.10, -.035), V(.120, .12, .038), .01, cut=True); low = blob(f, 380, BL); q = low.p - H; dye(low, BL2, ss(-.08, -.13, q[:, 2]) * .6); dye(low, '#8a2f7a', ss(-.078, -.066, q[:, 2]) * ss(.0, -.05, q[:, 1]))
tooth = [(horn([Z(x, -.165, -.085), Z(x * 1.03, -.185, -.03), Z(x, -.180, .012 + .02 * (x > 0))], .026, 6, 'cream', 3), 'jaw') for x in (.075, -.075)] + [(horn([Z(.0 + x, -.178, -.075), Z(x, -.184, -.035)], .016, 5, 'cream', 2), 'jaw') for x in (.022, -.022)]
eyes = [(eye(Z(.090 * x, -.118, .088), .060, (x * .14, -1, .02), 'amber', '#fffbe6', .50, 1.0, .5, '#3a68d8', .12, size=.80), 'Head') for x in (1, -1)]; brow = [(lock([Z(.03 * x, -.175, .185), Z(.10 * x, -.185, .200), Z(.20 * x, -.12, .165)], [.035, .062, .02], [.030, .036, .015], (0, -1, .6), SNOW, LI, 5, .3, 5), 'brow' + ('L' if x > 0 else 'R')) for x in (1, -1)]
hood = []
for i, a in enumerate(np.linspace(-150, 150, 17)): r = math.radians(a); d = V(math.sin(r), 0, math.cos(r)); o = Z(0, -.02, .05) + d * V(.235, 0, .235); hood.append((lock([o - d * .03 + V(0, .06, 0), o + d * .09 + V(0, -.085, 0), o + d * .20 + V(0, -.045, 0), o + d * (.29 + .06 * (i % 2)) + V(0, .05, -.03)], [.09, .125, .10, .012], [.05, .055, .04, .01], (0, -1, 0), SNOW, (LI, ROSE, MINT)[i % 3], 6, .3, 5), 'Head'))
hr = horn([Z(.15, .06, .27), Z(.31, .04, .38), Z(.37, -.02, .54), Z(.29, -.07, .66)], .080, 9, 'amber', 12, .03, 6); grade(hr, [(0, '#c8602e'), (.45, 'amber'), (1, '#fff3c8')], along(hr)); hr2 = mirror(hr); parts += [(head, 'Head'), (low, 'jaw'), *tooth, *eyes, *brow, *hood, (hr, 'Head'), (hr2, 'Head')]
# ---- mittens and their string
def mitten():
    f = Field((-.20, -.17, -.06), (.30, .17, .50), .0175); f.chain([V(0, 0, .02), V(0, 0, .12), V(0, 0, .28), V(0, 0, .36)], [.115, .138, .150, .115], .05); f.chain([V(.08, 0, .10), V(.185, 0, .16), V(.205, 0, .26)], [.065, .068, .055], .04); s = blob(f, 520, WARM); s.p[:, 1] *= .82; s.n = None; knit(s, np.clip(s.p[:, 2] / .47, 0, 1), np.arctan2(s.p[:, 1], s.p[:, 0]) / TAU, rows=10, n=12); c = turn([(.115, -.14), (.150, -.13), (.158, -.07), (.150, .0), (.118, .02)], 16, '#2fae9a', bump=lambda a, z: .045 * np.sign(np.sin(a * 8))); dye(c, '#fff1d6', ss(-.045, -.06, c.p[:, 2]) * ss(-.10, -.085, c.p[:, 2])); return fuse([s, at(c, (0, 0, 0), k=(1.08, .98, 1))])
M_ = np.stack([V(0, -1, 0), V(0, 0, -1), V(1, 0, 0)], 1); ml = at(mitten(), J['LeftHand'] + V(-.03, 0, 0), M_, 1.12); parts += [(ml, 'LeftHand'), (mirror(ml), 'RightHand')]
st = [J['LeftHand'] + V(-.12, .02, .13), lerp(J['LeftForeArm'], J['LeftHand'], .3) + V(0, .02, .24), J['LeftForeArm'] + V(0, .03, .29), J['LeftArm'] + V(.12, .05, .34), J['LeftArm'] + V(-.18, .20, .36), J['Head'] + V(.20, .36, .02)]; st = st + [q * [-1, 1, 1] for q in st[::-1]]; rp = rope(st, .022, WARM, 5); parts.append((rp, m.smooth(rp, m.weigh(rp.p, ['Spine2', 'Neck', 'Head'] + [s + b for s in ('Left', 'Right') for b in ('Shoulder', 'Arm', 'ForeArm', 'Hand')], .05), 1)))
# ---- the feet of a dancer
for s, x in (('Left', 1), ('Right', -1)): k = m.foot(s, BL, .92, 3, None, 300, 1.15, .82); dye(k, BL2, ss(.10, .02, k.p[:, 2]) * .6); parts.append((k, m.weigh(k.p, [s + 'Foot', s + 'ToeBase', s + 'Leg'], .012))); an = J[s + 'Foot'] + V(0, .01, .11); parts.append((at(turn([(.070, -.022), (.090, -.012), (.090, .012), (.070, .022)], 12, 'gold'), an), s + 'Leg'))
# ---- the snowball, hidden in the egg until it is wanted
bl = ball((0, 0, 0), .40, SNOW, 14, 10, .10, 3); dye(bl, LI, ss(.1, -.7, bl.normals()[:, 2]) * .6); parts.append((at(bl, m.head['ball']), 'ball'))
b_ = m.one(parts, reach=.25, low=.35)
# ================================================================ movements: a great weight, set down with care
AN = J['LeftFoot'][2]; FX = J['LeftFoot'][0] + .05; SIDES = (('Left', 1), ('Right', -1)); TP = 34; UPZ = .115
HOLD = lambda x, o: (o + V(.86 * x, -.42, -.56), unit(V(.35 * x, -.75, .45)), unit(V(-.2 * x, -.5, -1)), (x, .6, -.2))
def trunk(p, pitch=0, yaw=0, roll=0, dn=0.0, x=0.0, y=0.0, head=(0, 0, 0)): p.move('Hips', x, y, UPZ - .02 - dn); [p.rot(b, pitch / 3, yaw / 3, roll / 3) for b in ('Spine', 'Spine1', 'Spine2')]; p.rot('Head', *head)
def feet(p, L=None, R_=None):
    for (s, x), q in zip(SIDES, (L, R_)): y, z, q_, dx = (*(q or (0, 0, TP)), 0)[:4]; legs_(p, s, V(FX * x + dx, -y, AN + z + UPZ * min(1, q_ / TP) * (z >= 0)), q_, 16 * x, (.30 * x, -1, 0)); p.rot(s + 'ToeBase', -q_ * .85)
def arms(p, L=None, R_=None):
    o = place(p, 'Spine2')
    for (s, x), q in zip(SIDES, (L, R_)): reach(p, s, *(q or HOLD(x, o)))
def mingle(A, B, k): return (lerp(np.asarray(A[0]), np.asarray(B[0]), k), unit(lerp(np.asarray(A[1]), np.asarray(B[1]), k)), unit(lerp(np.asarray(A[2]), np.asarray(B[2]), k)), lerp(V(*A[3]), V(*B[3]), k))
def face(p, u, jaw=3, brow=0): p.rot('jaw', jaw + 2 * S_(u * 2)); p.rot('browL', 0, 0, -brow); p.rot('browR', 0, 0, brow)
def idle(u, p):
    b = S_(u * 2); c = bump(u, .44, .54, .60) + bump(u, .60, .64, .70) + bump(u, .70, .74, .86); c = min(c, 1.0); cc = float(ss(.40, .52, u) * ss(.92, .80, u)); trunk(p, 2 * b, 5 * S_(u), 3 * S_(u, .1), .015 * b, .05 * S_(u, .1), 0, (4 * b + 12 * cc, 20 * bump(u, .04, .16, .36) - 6 * cc, 8 * cc)); feet(p); o = place(p, 'Spine2')
    arms(p, *[mingle(HOLD(x, o + V(0, 0, .02 * b)), (o + V((.17 + .13 * (1 - c)) * x, -.96, -.22), unit(V(-.12 * x, -.55, 1)), V(-x, -.1, 0), (x, .2, -.5)), cc) for s, x in SIDES]); face(p, u, 4 + 8 * cc, 10 * cc)
m.clip('idle', 4.4, idle)
def walk(u, p): st = .56; b = S_(u * 2, .12); trunk(p, 4, 8 * S_(u, .02), -7 * S_(u, .12), .02 * b, .09 * S_(u, .12), 0, (0, -8 * S_(u, .02), 7 * S_(u, .12))); F = [step(u, ph, st, .20, .58) for ph in (0, .5)]; feet(p, *[(y, z, TP + 18 * z / .2) for y, z, _ in F]); o = place(p, 'Spine2'); arms(p, *[(o + V(1.02 * x, -.16 + .10 * S_(u, .25 + .5 * (x > 0)), -.24 + .16 * x * S_(u, .12)), unit(V(.8 * x, -.3, .55)), V(0, -.3, -1), (x, .5, -.6)) for s, x in SIDES]); face(p, u, 4)
m.clip('walk', 1.13, walk); print('    walk: %.2f m/s keeps the feet still' % (.56 / .58 / (len(m.clips['walk'][0]) / 30)))
def run(u, p): st = .96; b = S_(u * 2, .10); trunk(p, 13 + 3 * b, 12 * S_(u, .02), -6 * S_(u, .12), .06 - .06 * b, .06 * S_(u, .12), 0, (-10, -10 * S_(u, .02), 5 * S_(u, .12))); F = [step(u, ph, st, .34, .32) for ph in (0, .5)]; feet(p, *[(y + .06, z, TP + 40 * z / .34) for y, z, _ in F]); o = place(p, 'Spine2'); arms(p, *[(o + V(.98 * x, -.30 - .34 * x * S_(u, -.05), .02 + .22 * x * S_(u, .20)), unit(V(.5 * x, -.5, 1)), V(0, -1, -.3), (x, .6, -.6)) for s, x in SIDES]); face(p, u, 14, 8)
m.clip('run', .63, run); print('    run: %.2f m/s keeps the feet still' % (.96 / .32 / (len(m.clips['run'][0]) / 30)))
def swat(u, p):
    """the right mitten from high behind him down across"""
    g = key(u, (0, 0), (.28, 1), (.36, 1.05), (.48, 0), (1, 0)); s = key(u, (0, 0), (.35, 0), (LAND, 1), (.60, 1.15), (1, 0)); trunk(p, -6 * g + 18 * s, -26 * g + 32 * s, 8 * g - 6 * s, .02 * g + .08 * s, -.06 * g + .08 * s, -.10 * s, (0, 20 * g - 20 * s, 0)); feet(p, (.0, 0, TP), (.22 * s, bump(u, .28, .38, .46) * .16, TP)); o = place(p, 'Spine2'); H_ = HOLD(-1, o); A = (o + V(-1.00, .10, .72), unit(V(-.3, .3, 1)), V(0, -1, .2), (-1, .5, 0)); B = (o + V(.25, -1.16, -.46), unit(V(.55, -.8, -.25)), V(.4, 0, -1), (-1, .1, .3)); arms(p, None, mingle(mingle(H_, A, min(1, max(g, 0))), B, min(1, s))); face(p, u, 26 * bump(u, .2, .42, .7), -12)
m.clip('attack', 1.33, swat, False)
def clap(u, p):
    """both arms thrown wide, and together: a clap that blows the snow off the firs"""
    g = key(u, (0, 0), (.30, 1), (.37, 1.05), (.47, 0), (1, 0)); s = key(u, (0, 0), (.36, 0), (LAND, 1), (.62, 1), (1, 0)); trunk(p, -12 * g + 16 * s, 0, 0, -.04 * g + .10 * s, 0, .08 * g - .16 * s, (-8 * g + 4 * s, 0, 0)); feet(p); o = place(p, 'Spine2'); arms(p, *[mingle(mingle(HOLD(x, o), (o + V(1.22 * x, .12, .34), unit(V(x, .1, .35)), V(0, -1, 0), (x, .8, -.2)), min(1, max(g, 0))), (o + V(.15 * x, -1.12, -.22), unit(V(0, -1, .35)), V(-x, 0, 0), (x, .1, -.5)), s) for _, x in SIDES]); face(p, u, 24 * bump(u, .15, .4, .75), -14)
m.clip('attack2', 1.33, clap, False)
def snowball(u, p):
    """stoops, scoops, pats it round, up over his head with both mittens, and throws"""
    a = key(u, (0, 0), (.13, 1), (.18, 1), (.28, 0), (1, 0)); g = key(u, (0, 0), (.18, 0), (.32, 1), (.38, 1.06), (.47, 0), (1, 0)); s = key(u, (0, 0), (.38, 0), (LAND, 1), (.60, .9), (1, 0)); trunk(p, 46 * a - 16 * g + 24 * s, 0, 3 * S_(u * 9) * bump(u, .17, .24, .31), .20 * a + .06 * s - .05 * g, 0, .22 * a + .08 * g - .16 * s, (-24 * a - 6 * g, 0, 0)); feet(p); o = place(p, 'Spine2')
    lo = V(0, o[1] * .3 - .98, .40); hi = o + V(0, -.12, 1.12); th = o + V(0, -1.22, .28); k = float(ss(.02, .13, u)); c = lerp(lo, hi, float(ss(.18, .32, u))) + V(0, -.42, 0) * bump(u, .18, .25, .32); c = lerp(c, th, float(ss(.38, LAND, u))); w = .47 + .05 * abs(S_(u * 14)) * bump(u, .17, .22, .30); fr = float(ss(.55, .98, u))
    arms(p, *[mingle(mingle(HOLD(x, o), (c + V(w * x, .04, -.06), unit(V(.05 * x, -.5, .4 + .5 * g)), V(-x, -.1, .2), (x, .5, -.3)), k), HOLD(x, o), fr) for _, x in SIDES])
    if .10 < u < LAND + .012: setw(p, 'ball', c + V(0, -.06, .02) - V(0, 0, .40) * float(ss(.17, .10, u)), rx(u * 300))
    face(p, u, 10 * a + 26 * bump(u, .30, .44, .7), 8 * a - 12 * g)
m.clip('snowball', 2.2, snowball, False)
def drum(u, p):
    """he drums upon his belly and hoots; goes round"""
    n_ = 4; L = max(0, S_(u * n_)); R_ = max(0, S_(u * n_, .5)); trunk(p, -9 + 2 * S_(u * 8), 5 * S_(u * n_), 0, -.02, 0, .05, (-14, 0, 5 * S_(u * 2))); feet(p); o = place(p, 'Spine2'); arms(p, *[(o + V(.40 * x + .16 * x * q, -.88 - .24 * q, -.42 + .10 * q), unit(V(-.75 * x, -.15, .35)), V(-.3 * x, 1, 0), (x, .2, -.3)) for (_, x), q in zip(SIDES, (L, R_))]); face(p, u, 24 + 6 * S_(u * 4), 10)
m.clip('cast', 1.6, drum)
def hit(u, p): q = key(u, (0, 0), (.22, 1), (.5, .5), (1, 0)); trunk(p, -14 * q, 12 * q, 8 * q, .04 * q, .05 * q, .10 * q, (-10 * q, 10 * q, 10 * q)); feet(p, None, (-.10 * q, .10 * q, TP + 20 * q)); o = place(p, 'Spine2'); arms(p, *[mingle(HOLD(x, o), (o + V(.95 * x, -.62, .34), unit(V(.2 * x, -.2, 1)), V(0, -1, 0), (x, .5, -.2)), q) for _, x in SIDES]); face(p, u, 24 * q, 18 * q)
m.clip('hit', .5, hit, False)
def death(u, p):
    """totters on his toes, sits down with a bump, rolls on to his back; the feet go up, and slowly sink"""
    w = S_(u * 5) * bump(u, .0, .16, .36); a = key(u, (0, 0), (.22, .05), (.42, .50), (.47, .47), (.66, 1), (1, 1)); sit = float(ss(.22, .44, u)); p.move('Hips', .08 * w, .34 * sit, UPZ - .02 - .34 * sit); p.R['Hips'] = rx(-88 * a) @ ry(8 * w); p.rot('Spine1', 14 * sit * (1 - .4 * a), 0, 6 * w); p.rot('Head', 26 * a, 16 * float(ss(.6, .9, u)), 10 * w); up_ = bump(u, .44, .62, 1.35); G = glob(p, 'Hips'); o = place(p, 'Hips')
    for s, x in SIDES: rest = V(FX * x, 0, AN + UPZ); hj = o + G @ (J[s + 'UpLeg'] - hp); lay = hj + V(.10 * x, -.62, .10 + .52 * up_ - .10 * a); legs_(p, s, lerp(rest, lay, float(ss(.20, .55, u))), lerp(TP, -70 + 30 * up_ + 40, float(ss(.20, .55, u))), 16 * x, (.3 * x, -.4, 1) if u > .3 else (.3 * x, -1, 0)); p.rot(s + 'ToeBase', -TP * .85 * (1 - sit) + 10 * sit)
    o = place(p, 'Spine2'); G = glob(p, 'Spine2'); q = lambda v: o + G @ np.asarray(v, float); k = float(ss(.15, .60, u)); arms(p, *[mingle((*HOLD(x, o)[:1], *HOLD(x, o)[1:]), (q((.42 * x, -.80, -.44 + .10 * x)), unit(G @ V(-.9 * x, -.1, -.3)), G @ V(0, 1, 0), tuple(G @ V(x, .2, -.2))), k) for _, x in SIDES]); face(p, u, 18 * bump(u, .1, .4, .7) + 8 * a, 16)
m.clip('death', 2.1, death, False); m.ground('death', only=lambda u: u > .40)
lands(m, 'attack', 'attack2', 'snowball'); m.marks['mouth'] = ('Head', Z(0, -.22, -.05)); m.marks['hand_r'] = ('RightHand', J['RightHand'] + V(-.3, 0, 0)); print('    standing in idle: %.2f m high' % m.posed('idle', 0)[:, 2].max()); m.save(OUT)
