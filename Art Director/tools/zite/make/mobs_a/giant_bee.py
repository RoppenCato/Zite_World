"""giant_bee: a furry ball with a cross face, wings too large, breeches full of glowing pollen, a flower stuck between its feelers. It hangs at 1.2 m; its ground is z 0.   giant_bee.py out.glb"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from foe import *
OUT = args()[0]; Z0 = 1.18; O = V(0, 0, Z0); Q = lambda x, y, z: O + V(x, y, z)
GO, GO2, DK, CR, PO = '#ffb52e', '#ffdc5c', '#4b2a66', '#fff0c0', '#ff9a2a'
r = Rig({'root': (None, (0, 0, 0)), 'body': ('root', Q(0, -.04, .02), Q(0, .04, .02), .20), 'abd': ('body', Q(0, .12, -.01), Q(0, .30, -.08), .22), 'abd2': ('abd', Q(0, .32, -.09), Q(0, .46, -.20), .14), 'sting': ('abd2', Q(0, .47, -.21)), 'head': ('body', Q(0, -.20, .03), Q(0, -.36, .02), .16), 'jaw': ('head', Q(0, -.40, -.085))})
for n, y, z, dy in (('a', -.15, -.17, -.05), ('b', -.03, -.20, .01), ('c', .10, -.20, .06)): r.pair('leg' + n, 'body', Q(.10, y, z), Q(.17, y + dy, z - .10), .03); r.pair('shin' + n, 'leg' + n, Q(.17, y + dy, z - .10), Q(.15, y + dy * 2.2, z - .22), .025)
r.pair('wf', 'body', Q(.115, -.06, .185), Q(.60, -.10, .30), .02); r.pair('wb', 'body', Q(.115, .06, .175), Q(.45, .20, .24), .02); r.pair('ant', 'head', Q(.065, -.36, .155), Q(.11, -.44, .27), .02); r.pair('antb', 'ant', Q(.11, -.44, .27), Q(.17, -.53, .30), .02); r.pair('lid', 'head', Q(.1, -.4, .03)); r.noskin |= {'lidL', 'lidR', 'sting', 'jaw'}
f = Field(Q(-.38, -.36, -.42), Q(.38, .62, .40), .0125); f.ell(Q(0, -.03, .03), (.225, .215, .215)); M_ = R(24, 0, 0); f.ell(Q(0, .22, -.045), (.245, .265, .225), .07, M_); f.ell(Q(0, .37, -.13), (.155, .16, .15), .08, M_)
body = blob(f, 2100, GO, 1); q = body.p - O; ax = q[:, 1] * .90 - q[:, 2] * .42; band = lambda c, w: ss(w, w * .72, np.abs(ax - c)); dye(body, GO2, ss(.0, .8, body.normals()[:, 2]) * .5); dye(body, DK, np.maximum(band(.185, .045), np.maximum(band(.335, .045), ss(.43, .46, ax)))); dye(body, CR, ss(.02, -.06, ax) * ss(-.30, -.10, ax) * .85)
W = r.smooth(body, r.weigh(body, ['body', 'abd', 'abd2']), 3); parts = [(body, W)]
fur = fur_on(body, 230, lambda P_: .075 + .035 * ss(.0, -.08, P_[:, 1]), .062, lambda P_, N_: np.stack([N_[:, 0] * .2, np.full(len(P_), .9), np.full(len(P_), -.25)], 1), None, None, lambda P_, N_: .8 + .9 * ss(.05, -.05, P_[:, 1]) - .75 * ss(.40, .46, P_[:, 1]), 3, .50, 2); parts.append((fur, W[:, fur.root]))
# ---- the head
f = Field(Q(-.32, -.62, -.28), Q(.32, -.05, .30), .0095); f.ell(Q(0, -.31, .03), (.190, .160, .175)); f.ell(Q(0, -.385, -.055), (.125, .095, .090), .05); [f.limb(Q(.035 * x, -.445, .105), Q(.15 * x, -.385, .150), .026, .030, .03) for x in (1, -1)]
head = blob(f, 1100, GO, 0); q = head.p - O; dye(head, CR, ss(.0, -.05, q[:, 2]) * ss(-.30, -.38, q[:, 1])); dye(head, DK, ss(.115, .17, q[:, 2]) * ss(-.42, -.30, q[:, 1]) * .85); dye(head, '#ff8a5a', np.exp(-(((np.abs(q[:, 0]) - .135) / .035) ** 2 + ((q[:, 2] + .055) / .030) ** 2)) * ss(-.3, -.36, q[:, 1]) * .7); parts.append((head, 'head')); th = tree(head)
for x in (1, -1):
    s_ = 'lid' + ('L' if x > 0 else 'R'); look = unit((x * .55, -1, .05)); P, _ = hit(th, Q(.108 * x, -.40, .040) + look, -look); c = P - look * .038; e = eye((0, 0, 0), .083, look, '#8a3fd0', '#fff6e0', .50, 1, .55, None, 0, True, .92); e.p *= [1, 1, 1.16]; e.n = None; parts += [(at(e, c), 'head')]; l_ = lids((0, 0, 0), .083, look, GO, .20, .16, roll=17 * x); l_.p *= [1, 1, 1.16]; parts.append((at(l_, c), s_)); r.head[s_] = c; r.bones[s_] = ('head', c)
    a_ = pipe([Q(.06 * x, -.35, .15), Q(.085 * x, -.40, .225), Q(.12 * x, -.46, .275), Q(.165 * x, -.525, .29), Q(.185 * x, -.56, .265)], [.017, .014, .013, .013, .012], 6, 10, DK); wa = r.weigh(a_.p, ['ant' + s_[-1], 'antb' + s_[-1]], .015); parts.append((a_, wa)); k = ball(Q(.187 * x, -.566, .252), .033, PO, 9, 7); glow(k, '#ffc84a', .35); parts.append((k, 'antb' + s_[-1]))
    mn = horn([Q(.052 * x, -.455, -.085), Q(.060 * x, -.500, -.115), Q(.018 * x, -.522, -.125)], .022, 6, DK, 5); parts.append((mn, 'jaw'))
m, wj = mouth(th, (0, Z0 - .070), .105, .035, -.10, dark='#4a1c50', tongue=None, off=.004); parts.append((m, 'head'))
fl_ = fuse([at(petals(6, .062, .052, 'pink', 30, 'yellow', None, .32, 1, .1, 4, 1, 0), (0, 0, .055)), at(leaf(.08, .04, 'leaf', .3, .3, 3, 'lime', .5, 0), (0, 0, .03), aim_flat(30, 10)), at(leaf(.06, .035, 'leaf', .3, .3, 3, 'lime', .5, 0), (0, 0, .03), aim_flat(170, 10))]); parts.append((at(fl_, Q(-.075, -.27, .165), R(14, -24, 0), 1.25), 'head'))
# ---- legs, the hind ones in breeches of pollen
for x, s_ in ((1, 'L'), (-1, 'R')):
    for n in 'abc':
        A, B, E_ = r.head['leg' + n + s_], r.head['shin' + n + s_], r.tip['shin' + n + s_]; lg = pipe([A + V(-.03 * x, 0, .04), A, B, lerp(B, E_, .7), E_ + V(0, -.03, -.005)], [.030, .030, .028, .022, .016], 6, 9, DK); parts.append((lg, r.weigh(lg.p, ['leg' + n + s_, 'shin' + n + s_], .02)))
        if n == 'c':
            for i, (dx, dy, dz, rr) in enumerate(((0, .01, -.045, .062), (.022, .03, -.01, .042), (-.012, .028, -.085, .044))): pb = ball(B + V(dx * x, dy, dz) + V(.018 * x, 0, -.01), rr, PO, 9, 7, .12, i + 3); spots(pb, '#ffe45a', i, 40, .5); pb.a[:] = .52; parts.append((pb, 'shin' + n + s_))
# ---- the sting
st = horn([Q(0, .435, -.19), Q(0, .53, -.265), Q(0, .575, -.375)], .050, 8, DK, 9, .03, 0, None, (0, 1, 0), .75); q = st.p - O; glow(st, '#c77bff', .25, ss(-.24, -.33, q[:, 2])); parts.append((st, 'sting'))
# ---- the wings: painted glass
wf = insect_wing(.66, .30, a=.60); wb = insect_wing(.44, .24, '#e8f8ff', '#ffe2b8', a=.60, cut=0)
for x, s_ in ((1, 'L'), (-1, 'R')):
    for w_, n, yw, up in ((wf, 'wf', -14, 24), (wb, 'wb', 26, 14)): k = at(w_, (0, 0, 0), R(0, 0, yw) @ R(0, -up, 0)); k = k if x > 0 else mirror(k); parts.append((at(k, r.head[n + s_]), n + s_))
r.one(parts, reach=.09, ground=None, ao=.55, low=.35)
# ================================================================ movements
BEAT = 10
def lid(p, k): p.rot('lidL', k); p.rot('lidR', k)
def flap(p, t, amp=42, mean=6, rate=BEAT):
    a = amp * math.sin(TAU * rate * t) + mean; b_ = amp * .8 * math.sin(TAU * rate * t - .9) + mean; k = 12 * math.cos(TAU * rate * t)
    for s_ in 'LR': p.lift('wf' + s_, a); p.lift('wb' + s_, b_); p.rot('wf' + s_, k)
def legs(p, u, sway=6, back=0, turns=1, curl=0):
    for i, n in enumerate('abc'):
        for j, s_ in enumerate('LR'): o = i * .13 + j * .37; p.rot('leg' + n + s_, -back - curl + sway * S(u * turns + o)); p.rot('shin' + n + s_, -back * .5 + curl * 1.6 + sway * 1.3 * S(u * turns + o - .15))
def feel(p, u, a=8, turns=2): [(p.rot('ant' + s_, a * S(u * turns + o), 0, a * .6 * S(u * turns + o + .2)), p.rot('antb' + s_, a * 1.5 * S(u * turns + o - .12))) for s_, o in (('L', 0), ('R', .22))]
blink = lambda u, *t: sum(64 * bump(u, q - .02, q, q + .03) for q in t)
def idle(u, p):
    flap(p, u * 3.0); lid(p, blink(u, .31, .36, .80)); legs(p, u, 7, 0, 2); feel(p, u); p.move('body', .05 * S(u), .03 * S(u, .3), .055 * S(u * 2)); p.rot('body', 4 + 4 * S(u * 2, .2), 7 * S(u, .1), 6 * S(u, .25)); p.rot('head', 5 * S(u * 2, .05), 12 * S(u, .35), 6 * S(u * 2, .4)); p.rot('abd', -6 * S(u * 2, .1)); p.rot('abd2', -7 * S(u * 2, .0)); p.rot('jaw', 10 * abs(S(u * 4)))
def fly(secs, lean, bob):
    def f(u, p): flap(p, u * secs); lid(p, 8); legs(p, u, 6, lean * 1.1, 1); feel(p, u, 6, 1); p.move('body', .02 * S(u), 0, bob * S(u, .1)); p.rot('body', lean + 4 * S(u, .3), 3 * S(u), 5 * S(u, .25)); p.rot('head', -lean * .7); p.rot('abd', -lean * .25 + 5 * S(u, .0)); p.rot('abd2', 6 * S(u, -.12)); [p.rot('ant' + s_, -lean * .8) for s_ in 'LR']
    return f
def stab(tell, hit_, back, up, lunge):
    """the tail is curled under, held, and driven forward: lands at hit_"""
    def f(u, p, secs):
        flap(p, u * secs, 42 + 8 * bump(u, 0, tell, hit_)); feel(p, u, 5); g = key(u, (0, 0), (tell * .7, 1), (tell, 1), (hit_, 0), (1, 0)); t = key(u, (0, 0), (tell, 0), (hit_, 1), (hit_ + .10, .9), (1, 0)); lid(p, 20 * g + 10 * t); p.move('body', 0, back * g - lunge * t, up * g + .04 * t); p.rot('body', -22 * g - 84 * t); p.rot('abd', -26 * g - 24 * t); p.rot('abd2', -30 * g - 14 * t); p.rot('sting', -20 * g - 10 * t); p.rot('head', 20 * g + 58 * t); legs(p, u, 4, -14 * g, 2, 30 * t); p.rot('jaw', 16 * t); q = .012 * g * S(u * secs * 9); p.move('body', q, 0, 0)
    return f
s1 = stab(.27, .46, .14, .10, .46); r.clip('idle', 3.0, idle); r.clip('walk', .80, fly(.80, 14, .035)); r.clip('run', .50, fly(.50, 28, .04)); r.clip('attack', .87, lambda u, p: s1(u, p, .87), False)
def ram(u, p):      # backs off, puts its head down, butts: lands at .50
    flap(p, u * .93, 46); feel(p, u, 5); g = key(u, (0, 0), (.30, 1), (.38, .9), (.50, 0), (1, 0)); t = key(u, (0, 0), (.36, 0), (.50, 1), (.58, .75), (1, 0)); lid(p, 22 * max(g, t)); p.move('body', 0, .22 * g - .42 * t, .10 * g - .10 * t); p.rot('body', -12 * g + 30 * t); p.rot('head', 16 * g + 8 * t - 16 * bump(u, .5, .58, .8)); p.rot('abd', 8 * g - 20 * t); p.rot('abd2', 6 * g - 16 * t); legs(p, u, 4, 30 * t, 2); p.rot('jaw', 24 * g)
r.clip('attack2', .93, ram, False)
def cast(u, p):      # it shakes itself and the pollen flies
    flap(p, u * 1.4, 50); g = key(u, (0, 0), (.25, 1), (.75, 1), (1, 0)); lid(p, 40 * g); legs(p, u, 5 + 14 * g, 0, 9); feel(p, u, 6 + 12 * g, 7); w = math.sin(TAU * u * 1.4 * 7); p.move('body', 0, 0, .14 * g); p.rot('body', -14 * g, 9 * g * w, 14 * g * w); p.rot('head', 8 * g, -12 * g * w, -10 * g * w); p.rot('abd', -8 * g, 14 * g * w); p.rot('abd2', 0, 16 * g * math.sin(TAU * u * 1.4 * 7 - .8)); p.rot('jaw', 14 * g)
r.clip('cast', 1.40, cast, False)
def hurt(u, p): flap(p, u * .5, 30, 20 * bump(u, 0, .2, 1)); g = key(u, (0, 0), (.2, 1), (.55, .4), (1, 0)); lid(p, 60 * g); feel(p, u, 14, 2); legs(p, u, 5, 0, 1, 34 * g); p.move('body', .05 * g, .20 * g, -.06 * g); p.rot('body', -30 * g, 12 * g, 18 * g); p.rot('head', 26 * g, -14 * g); p.rot('abd', -18 * g); p.rot('abd2', -16 * g)
r.clip('hit', .50, hurt, False); LOW = [0.0]
def death(u, p):      # wings stop, it drops on its back, bounces once, its legs fold
    a = key(u, (0, 0), (.14, .0), (.46, 1), (1, 1)); fall = np.interp(u, [0, .10, .20, .30, .38, .44, .52, .60, .66, .70, .74, 1], [0, -.05, .06, .38, .72, 1.0, .885, .885, 1.0, .975, 1.0, 1.0]); j = key(u, (0, 0), (.44, 0), (.62, 1), (1, 1)); w = 1 - a; flap(p, u * 1.4, 42 * w * (u < .42), 0)
    for s_ in 'LR': p.lift('wf' + s_, -20 * a); p.lift('wb' + s_, -12 * a); p.rot('wf' + s_, 0, (10 if s_ == 'L' else -14) * a)
    lid(p, 70 * key(u, (0, 0), (.08, .9), (.2, .2), (.45, 1), (1, 1))); p.move('body', 0, .10 * a, -fall * LOW[0]); p.rot('body', -18 * bump(u, 0, .1, .3), 26 * a, 0); p._put('body', ry(168 * a)); p.rot('head', -16 * a, 0, 10 * a); p.rot('abd', -10 * a); p.rot('abd2', -14 * a); legs(p, u, 9 * bump(u, .1, .4, .75), 0, 6, 46 * j); feel(p, u, 10 * w, 3); [p.rot('ant' + s_, 20 * a) for s_ in 'LR']; p.rot('jaw', 16 * a)
r.clip('death', 1.40, death, False); LOW[0] = float(np.quantile(r.posed('death', len(r.clips['death'][0]) - 1)[:, 2], .03)); r.clip('death', 1.40, death, False)
s2 = stab(.52, .66, .22, .36, .80); r.clip('sting', 1.30, lambda u, p: s2(u, p, 1.30), False)
part(r, 'windup', 'sting', 0, .66)
r.save(OUT)
