"""giant_scorpion, Goldsands: amber glass from claw to tail, light gathered within it, a leaf and a beetle caught in its back since the old kings; its sting is a brass lantern with a turquoise flame, and one moth cannot leave it alone.   giant_scorpion.py out.glb"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dune import *
OUT = args()[0]
b = Many(h=.52, body=(.84, .72, .36), abdomen=(.60, .60, .34), pairs=4, reach=(.78, .84, .90, .98), knee=.66, fan=(38, 10, -20, -56), lift=6, claws=(.92, .58), tail=(2.0, 6), feelers=True, head=.20, jaw=.10); J = b.J; H, D, A = J['body'], J['head'], J['abdomen']
AM, HOT, RED, DEEP, PALE = '#f2761c', '#ffc93c', '#b01c42', '#521545', '#fff0b8'
T_ = ['tail%d' % i for i in range(1, 7)]; TP = b.tip['tail6']; TD = unit(TP - J['tail6']); LM = aim(TD); LN = TP + TD * .20      # the lantern goes on along the tail
b.bone('moth', 'root', LN + V(.22, -.10, .10)); b.pair('mw', 'moth', LN + V(.225, -.10, .10), LN + V(.30, -.10, .12)); b.pair('lid', 'head', D + V(.12, -.02, .13))
b.bone('sting', 'tail6', TP + TD * .36, TP + TD * .70, .03)
spot(b, 'tip', 'sting', TP + TD * .70); [spot(b, 'hand_' + q, 'claw' + s, b.tip['claw' + s]) for q, s in (('r', 'R'), ('l', 'L'))]
parts = []
def glass(k, c=None, deep=1.0, core=1.0, heart=HOT, mid=AM, far=None):
    """light gathers in the middle of a piece, its edges are dark and red; above a clear glint"""
    n = k.normals(); q = k.p - (k.p.mean(0) if c is None else c); r = np.linalg.norm(q / (np.ptp(k.p, 0) / 2 + 1e-6), axis=1) if far is None else far; paint_(k, mid); dye(k, RED, ss(.55, 1.05, r) * .95 * deep); dye(k, DEEP, np.maximum(ss(.1, -.8, n[:, 2]) * .85, ss(.95, 1.25, r) * .8) * deep); g = ss(.80, .10, r) * core; dye(k, heart, g * .95); k.a = 1 - np.clip(g * .62, 0, .62); return k
def pane(k, at_, out, w=.05, h=.10, roll=0, bone=None):
    """a window of light on the glass"""
    q = sign_on(k, stroke([(-.10 * w, -h / 2), (.18 * w, 0), (-.10 * w, h / 2)], [w * .25, w, w * .25], '#fffbe6', .22, 4), at_, out, lift=.004, roll=roll)
    if q is not None: parts.append((q, bone))
def plate(y0, y1, w0, w1, h0, h1, z, n=11, m=5, thick=.028, keel=.05, tip=.03):
    """a plate over the back, its hind rim standing up a little over the next"""
    net = []
    for i, v in enumerate(np.linspace(0, 1, m)):
        w, h = lerp(w0, w1, v), lerp(h0, h1, v); lip = tip * ss(.6, 1, v); net.append([(math.sin(t) * w * (1 + lip), lerp(y0, y1, v) + .10 * w * (1 - math.cos(t)) , z + (math.cos(t) - .1) * h * (1 + lip * 2) + keel * h * math.exp(-(t / .22) ** 2)) for t in np.linspace(-1.62, 1.62, n)])
    s = cloth(np.array(net), AM, thick); return s
# ---- body: a soft belly and plates of glass over it
f = Field(V(-.6, -.75, .15), V(.6, 1.05, .9), .019); f.ell(H + V(0, -.02, -.03), (.33, .42, .135)); f.ell(A + V(0, .22, -.05), (.265, .34, .125), .08); be = glass(blob(f, 650, AM, 1), None, 1, .5); w_ = ss(.24, .42, be.p[:, 1]); parts.append((be, b.share(be, {'body': 1 - w_, 'abdomen': w_})))
f = Field(H + V(-.5, -.58, -.14), H + V(.5, .28, .40), .0135); f.ell(H + V(0, -.05, .05), (.355, .36, .175)); f.ell(H + V(0, -.27, .13), (.20, .16, .11), .07); f.ell(H + V(0, .02, .17), (.09, .26, .07), .07); [f.limb(H + V(.13 * x, .10, .185), H + V(.26 * x, -.18, .10), .035, .025, .04) for x in (1, -1)]; [f.ell(H + V(.125 * x, -.39, .145), (.085, .07, .08), .02, cut=True) for x in (1, -1)]; f.ell(H + V(0, 0, -.20), (.6, .6, .17), .02, cut=True)
ca = blob(f, 1300, AM, 1); q = ca.p - H; ca = glass(ca, None, 1.0, 1.0, far=np.sqrt((q[:, 0] / .40) ** 2 + ((q[:, 1] + .06) / .44) ** 2)); parts.append((ca, 'body')); pane(ca, H + V(-.20, -.24, .2), V(-.55, -.45, 1), .05, .15, 30, 'body'); pane(ca, H + V(-.27, -.07, .2), V(-.8, -.2, 1), .032, .07, 10, 'body')
for i in range(4): v = i / 3; pl = plate(.30 + .155 * i, .52 + .155 * i, .335 - .035 * i, .325 - .045 * i, .235 - .012 * i, .225 - .020 * i, H[2] + .02 + .012 * i, thick=.026); u_ = np.abs(pl.p[:, 0]) / .33; vv = (pl.p[:, 1] - (.30 + .155 * i)) / .22; pl = glass(pl, None, 1, .9, far=np.maximum(u_ * 1.05, ss(.35, 1.0, vv) * 1.05)); parts.append((pl, b.share(pl, {'body': np.full(len(pl.p), max(0, .7 - i)), 'abdomen': np.full(len(pl.p), 1 - max(0, .7 - i))})))
# what the resin took: a leaf, a beetle, some bubbles
tca = ca; sg = lambda s_, at_, out, **kw: (lambda k: parts.append((k, 'body')) if k is not None else None)(sign_on(tca, s_, at_, out, **{**dict(lift=.006, up=(0, 1, 0)), **kw}))
lf = fuse([fan_([(math.sin(t) * .055 * abs(math.sin(t / 2)) ** .8, -math.cos(t) * .12) for t in np.linspace(0, TAU, 15)[:-1]], '#8a2a3a', 1.0), stroke([(0, -.16), (0, .10)], [.010, .004], HOT, .7), *[stroke([(0, z), (.032 * x, z + .035)], [.007, .003], HOT, .7, 2) for z in (-.06, -.01, .04) for x in (1, -1)]]); sg(lf, H + V(-.155, -.02, .22), (-.35, 0, 1), roll=28)
bt = fuse([dot(.040, '#7a2440', 1.0, 10), at(dot(.024, '#7a2440', 1.0, 8), (0, -.001, .050)), *[stroke([(.02 * x, z), (.062 * x, z + .012), (.075 * x, z - .018)], [.010, .009, .005], '#7a2440', 1.0, 3) for x in (1, -1) for z in (-.022, .004, .03)], stroke([(0, -.036), (0, .034)], [.005, .005], HOT, .7, 2)]); sg(bt, H + V(.165, .06, .22), (.35, .1, 1), roll=-30, size=1.15)
for x, y, r in ((.05, -.08, .018), (.09, -.13, .011), (-.05, .14, .015), (-.02, .19, .009), (.24, -.12, .012)): sg(hoop(r, r * .5, PALE, .35, 9), H + V(x, y, .24), (x, 0, 1))
# ---- the face: two large eyes under heavy lids, fangs like little claws
for x, s in ((1, 'L'), (-1, 'R')):
    c = H + V(.118 * x, -.385, .150); lk = (.24 * x, -1, .08); l_ = 'lid' + s; b.head[l_] = c; b.bones[l_] = ('head', c); parts += [(eye(c, .070, lk, '#36d9d0', '#fff6d8', .40, 1.6, .55, None, 0, True, .78), 'head'), (lids(c, .070, lk, RED, .26 if x > 0 else .14, .14, 1.12, roll=24 * x), l_)]
    br = metal(horn([H + V(.045 * x, -.455, .195), H + V(.13 * x, -.445, .245), H + V(.225 * x, -.36, .255), H + V(.285 * x, -.27, .285)], .026, 6, RED, 5), 'copper'); parts.append((br, 'head'))
    a, t = J['feel' + s], b.tip['feel' + s]; m_ = lerp(a, t, .5) + V(.03 * x, -.03, .03); parts += [(glass(pipe([a + V(0, .05, 0), m_, t], [.040, .048, .026], 7, 5, AM)), 'feel' + s), (horn([t + V(.012 * x, .01, 0), t + V(.018 * x, -.06, -.02), t + V(-.012 * x, -.10, -.035)], .020, 5, DEEP, 3), 'feel' + s)]
    a, t = J['jaw' + s], b.tip['jaw' + s]; parts.append((horn([a + V(0, .03, 0), lerp(a, t, .6) + V(.02 * x, 0, 0), t], .030, 5, PALE, 3), 'jaw' + s))
# ---- legs of glass on dark joints
for i, s in b.FEET:
    L = b.leg(i, s, .062, AM, DEEP, 1.0, 6, [(.62, 1.10, .66), (.66, .95, .52), (.46, .46, .08)], None, .90, 5); P = b.line(i, s)
    for k, bn in L:
        if len(k.p) < 40 and False: pass
        j = 'abc'.index(bn[2]) if bn[0] == 'l' else 0; seg = P[min(j, 2) + 1] - P[min(j, 2)]; t = np.clip((k.p - P[min(j, 2)]) @ seg / (seg @ seg), 0, 1)
        if np.ptp(t) > .5: n = k.normals(); paint_(k, AM); dye(k, RED, np.maximum(ss(.38, .06, t), ss(.60, .92, t)) * .95); g = np.exp(-((t - .48) / .16) ** 2); dye(k, HOT, g * .9); dye(k, DEEP, ss(-.2, -.9, n[:, 2]) * .6); dye(k, DEEP, ss(.55, 1, t) * (j == 2)); k.a = 1 - .45 * g * (j < 2)
    parts += L
# ---- the claws: the right one twice the left
for s, x, k in (('L', 1, .92), ('R', -1, 1.36)):
    E, W_, T = b.head['armb' + s], b.head['claw' + s], b.tip['claw' + s]; S0 = b.head['arma' + s]; parts += [(glass(pipe([S0, lerp(S0, E, .5) + V(0, 0, .02), E], [.055, .078, .058], 7, 6, AM)), 'arma' + s), (glass(pipe([E, lerp(E, W_, .5) + V(.02 * x, 0, .015), W_], [.058, .092, .060], 7, 6, AM)), 'armb' + s), (ball(E, .062, DEEP, 8, 6), 'armb' + s), (ball(W_, .060, DEEP, 8, 6), 'claw' + s)]
    d = T - W_; Lc = float(np.linalg.norm(d)); r = Lc * .30 * k; f = Field(np.minimum(W_, T) - r * 1.7, np.maximum(W_, T) + V(1, 1, 1) * r * 1.7 - V(0, 0, 0), Lc / 27 * (.8 + .2 * k)); e_ = unit(d); sd = unit(np.cross(e_, V(0, 0, 1))) * (1 if np.cross(e_, V(0, 0, 1))[0] * x > 0 else -1)
    f.ell(lerp(W_, T, .36), (r, Lc * .36 * k ** .4, r * .84), r * .3, aim_(d)); f.chain([lerp(W_, T, .55) + sd * r * .55, lerp(W_, T, .92) + sd * r * .72, T + e_ * Lc * .22 * k + sd * r * .10], [r * .50, r * .34, r * .06], r * .3); f.ell(W_, (r * .42,) * 3, r * .3); [f.ell(lerp(W_, T, t) + sd * r * 1.02, (r * .16,) * 3, r * .10) for t in (.25, .45, .65)]
    pm = blob(f, 460 if k > 1 else 360, AM); pm = glass(pm, None, 1.1, 1.0, far=np.linalg.norm((pm.p - lerp(W_, T, .36)) / (r * 1.5), axis=1)); parts.append((pm, 'claw' + s)); pane(pm, lerp(W_, T, .36) + V(-.25, -.1, .9) * r, V(-.3, -.15, 1), .05 * k, .15 * k, 60 - 20 * x, 'claw' + s); N = b.head['nip' + s]; N = lerp(W_, T, .50) - sd * r * .62; b.head['nip' + s] = N; b.bones['nip' + s] = ('claw' + s, N); TT = T + e_ * Lc * .18 * k - sd * r * .02; nip = horn([N - e_ * r * .3, lerp(N, TT, .45) - sd * r * .42, TT], r * .40, 7, AM, 5); parts.append((glass(nip, None, 1.1, .8), 'nip' + s))
    parts += [(horn([lerp(N, TT, t) - sd * r * (.42 - .1 * t) + e_ * 0, lerp(N, TT, t) - sd * r * .05 + e_ * r * .05], r * .11, 4, PALE, 2), 'nip' + s) for t in (.35, .62)]
# ---- the tail: beads of glass with thorns, and the lantern
for i, n_ in enumerate(T_):
    a, t = J[n_], b.tip[n_]; L_ = float(np.linalg.norm(t - a)); r = lerp(.150, .100, i / 5); k = turn([(r * .45, -.02 * L_), (r * .92, .10 * L_), (r * 1.04, .42 * L_), (r * .98, .72 * L_), (r * .60, .95 * L_), (r * .40, 1.02 * L_)], 9, AM, (1, .92)); z = k.p[:, 2] / L_; ang = np.arctan2(k.p[:, 1], k.p[:, 0]); paint_(k, AM); g = np.exp(-((z - .45) / .24) ** 2); dye(k, RED, ss(.42, .08, z) * .95 + ss(.62, .90, z) * .95); dye(k, DEEP, ss(.16, .0, z) * .9 + ss(.88, 1.0, z) * .9); dye(k, HOT, g * .95); k.a = 1 - .6 * g; k = at(k, a, aim(t - a)); parts.append((k, n_)); o1 = unit(V(-1, -.75, .5)); o1 = unit(o1 - unit(t - a) * (o1 @ unit(t - a))); pane(k, lerp(a, t, .45) + o1 * r, o1, .034, .13 * r / .15, 0, n_); bk = aim(t - a) @ V(0, 1, 0)
    bk = bk if bk @ (V(0, .4, 1.2) - V(0, 0, 0) - (a - V(0, .8, .6)) * 0) > -9 else -bk; out = unit(np.cross(V(1, 0, 0), t - a)); out = out if out @ unit(a - V(0, .15, .95)) > 0 else -out; parts.append((horn([lerp(a, t, .55) + out * r * .8, lerp(a, t, .75) + out * r * 1.55, lerp(a, t, 1.05) + out * r * 1.75], .034, 5, DEEP, 3), n_))
B_ = lambda k: metal(k, 'brass'); lp = []
lp.append(B_(turn([(.035, -.03), (.055, .0), (.050, .02), (.105, .055), (.125, .075), (.125, .095), (.09, .10)], 6, 'gold'))); lp.append(B_(turn([(.09, .285), (.128, .29), (.128, .310), (.10, .335), (.060, .365), (.040, .372)], 6, 'gold')))
for i in range(6): a = i / 6 * TAU; c, s_ = math.cos(a), math.sin(a); lp.append(B_(pipe([(c * .112, s_ * .112, .085), (c * .128, s_ * .128, .19), (c * .114, s_ * .114, .295)], .0125, 4, 4, 'gold')))
fl = turn([(.02, .10), (.080, .135), (.088, .180), (.060, .235), (.025, .275), (0, .292)], 9, '#26d8d0'); dye(fl, '#e8fff6', ss(.09, .02, np.hypot(fl.p[:, 0], fl.p[:, 1])) * .3 + ss(.24, .12, fl.p[:, 2]) * .55); fl.a[:] = .05; lp.append(fl); lp.append(at(B_(turn([(.030, -.008), (.046, 0), (.030, .008), (.030, -.008)], 10, 'gold')), (0, -.13, .30), (0, 90, 0)))
parts.append((at(fuse(lp), TP - TD * .02, LM), 'tail6')); cu = unit(np.cross(V(1, 0, 0), TD)); cu = cu if cu[2] < 0 else -cu; q0 = TP + TD * .335; stg = horn([q0, q0 + TD * .12 + cu * .0, q0 + TD * .24 + cu * .07, q0 + TD * .31 + cu * .17], .052, 8, DEEP, 8); dye(stg, RED, ss(.3, .05, (stg.p - q0) @ TD)); dye(stg, '#5ffbe8', ss(.24, .32, (stg.p - q0) @ TD + (stg.p - q0) @ cu * .3)); stg.a = 1 - .9 * ss(.22, .32, (stg.p - q0) @ TD + (stg.p - q0) @ cu * .3); parts.append((stg, 'sting'))
# ---- the moth
mc = J['moth']; mo = [ball(mc + V(0, 0, 0), (.016, .036, .016), '#fff0d8', 7, 5), pipe([mc + V(.006, -.034, .008), mc + V(.018, -.058, .022)], .004, 3, 2, 'violet'), pipe([mc + V(-.006, -.034, .008), mc + V(-.018, -.058, .022)], .004, 3, 2, 'violet')]; parts.append((fuse(mo), 'moth'))
for x, s in ((1, 'L'), (-1, 'R')): w1 = slab([(0, -.02), (.05, -.035), (.085, .02), (.075, .06), (.02, .035)], .006, .001, '#ffd9f0'); dye(w1, 'violet', ss(.05, .085, w1.p[:, 0])); w1 = at(w1, (0, 0, 0), (90, 0, 0)); w1.p = w1.p * [1, -1, 1]; w1.f = w1.f[:, ::-1]; w1 = w1 if x > 0 else mirror(w1); w1.p += mc + V(.008 * x, 0, .006); w1.a[:] = .55; parts.append((w1, 'mw' + s))
b.one(parts, reach=.13)
# ================================================================ movements
TB = J['tail1']; REST = b.tip['sting']
def flutter(u, p, turns=2, far=1.0):
    """round and round the lantern, wherever that is"""
    G, P = foe.fk(p); c = P['tail6'] + G['tail6'] @ (LN - J['tail6']); a = TAU * (u * turns); q = c + V(math.cos(a) * .26, math.sin(a) * .26, .06 + .09 * S_(u * turns * 1.5 if False else u * turns * 2, .1)) * far; foe.place(p, 'moth', q, rz(math.degrees(a) + 180) @ rx(-14)); f_ = 58 * S_(u * 12 * turns); p.rot('mwL', 0, 0, -f_ + 10); p.rot('mwR', 0, 0, f_ - 10)
def life(u, p, s=0, lid=0, turns=2, blink=True):
    [p.rot('lid' + x, lid + (60 * bump(u, .30, .33, .37) if blink else 0)) for x in 'LR']; flutter(u, p, turns)
def tailto(p, to, k=1.0, pole=(0, .3, 1)):
    """the sting at that place, k of the way"""
    G, P = foe.fk(p); tip = P['sting'] + G['sting'] @ (b.tip['sting'] - b.head['sting']); own = {n: p.R.get(n, np.eye(3)).copy() for n in T_}; reach_to(b, p, T_ + ['sting'], lerp(tip, np.asarray(to, float), 1.0), pole)
    if k < .999:
        for n in T_: p.R[n] = foe._slerp(own[n], p.R[n], k)
        p.R['sting'] = foe._slerp(np.eye(3), p.R['sting'], k)
b.idle(secs=3.6, also=lambda u, p, s: life(u, p), tap=((2, 'L', .15), (4, 'R', .60)))
b.walk(secs=.86, also=lambda u, p, s: life(u, p, 0, 0, 1, False)); b.run(secs=.42, also=lambda u, p, s: ([p.rot(n, -3) for n in T_], life(u, p, 0, 10, 1, False)))
b.pinch('attack', .93, also=lambda u, p, s: life(u, p, 0, -10, 1, False), reach=.75); b.clip_ = b.clip
def strike(name, secs, hit, far=1.55, big=1.0, sway=0.0):
    """the lantern sinks far behind it, trembles, and comes over its head in one arc"""
    def f(u, p):
        k = b.h; g = key(u, (0, 0), (hit * .55, 1), (hit * .86, 1.06), (hit, 0), (1, 0)); s = key(u, (0, 0), (hit * .84, 0), (hit, 1), (hit + .12, 1), (min(.97, hit + .42), 0), (1, 0)); p.move('body', 0, (.24 * g - .55 * s) * k * big, (-.22 * g + .04 * s) * k); p.rot('body', -9 * g * big + 13 * s); p.rot('head', 6 * g - 8 * s); p.rot('abdomen', -6 * g + 12 * s); [b.arm(p, x, 26 * g * big, 0, 30 * g, 34 * g - 8 * s) for x in 'LR']; [p.rot('jaw' + x, -26 * g - 10 * s) for x in 'LR']; [p.rot('feel' + x, -24 * g) for x in 'LR']; q = sway * S_(u * 5 / hit) * ss(hit * .3, hit * .55, u) * ss(hit * .95, hit * .85, u)
        G, P = foe.fk(p); bk = P['tail1'] + V(q * .16, .98 + .08 * big, 1.72); fw = V(0, -far, .10); w = max(min(g, 1), s)
        if u < hit * .86: to = lerp(REST + V(0, 0, 0), bk, min(g, 1)); tailto(p, to, 1.0)
        elif u <= hit + .12: v = key(u, (hit * .86, 0), (hit, 1), (1, 1)); a = math.pi * v; c = (bk + fw) / 2; to = c + (bk - c) * math.cos(a) + V(0, 0, .62) * math.sin(a); tailto(p, to)
        else: v = key(u, (hit + .12, 0), (min(.97, hit + .45), 1), (1, 1)); to = lerp(fw, REST, v) + V(0, 0, .55) * math.sin(math.pi * v); tailto(p, to)
        life(u, p, 0, -14 * w, 1, False); b.feet(p, {(1, x): V(0, -.12 * s, .25 * k * bump(u, hit * .7, hit * .85, hit)) for x in 'LR'})
    b.clip(name, secs, f, False)
strike('attack2', 1.10, .50, 1.40, .8); strike('tail_strike', 1.70, .45, 1.75, 1.25, 1.0)
def call(u, p, s): g = key(u, (0, 0), (.3, 1), (.8, 1), (1, 0)); [p.rot(n, 5 * g * S_(u * 6 - .08 * i), 9 * g * S_(u * 3 - .1 * i)) for i, n in enumerate(T_)]; [b.arm(p, x, 26 * g, 0, 30 * g * abs(S_(u * 5)), 30 * g) for x in 'LR']; life(u, p, 0, -12 * g, 2, False)
b.call('cast', 1.6, also=call); b.flinch(also=lambda u, p, s: life(u, p, 0, 50 * bump(u, 0, .2, .8), 1, False))
def dead(u, p):
    a = key(u, (0, 0), (.14, -.25), (.42, 1), (.50, .92), (.58, 1), (1, 1)); t = key(u, (0, 0), (.30, .1), (.66, 1), (.73, .94), (.80, 1), (1, 1)); g = bump(u, 0, .14, .36); p.move('body', 0, .10 * g, -.27 * max(a, 0) + .10 * g); p.rot('body', -14 * g + 3 * a, 0, 7 * max(a, 0)); p.rot('head', 10 * a); p.rot('abdomen', 4 * a, 6 * a); [b.arm(p, x, 24 * g - 14 * max(a, 0), .35 * max(a, 0), 22 * g + 14 * max(a, 0), 26 * g + 14 * max(a, 0)) for x in 'LR']; tailto(p, lerp(REST + V(0, .35 * g, .1 * g), V(1.62, -.10, .10), t) + V(0, 0, .30) * math.sin(math.pi * t), 1.0, (.3, .3, 1)); [p.rot('lid' + x, 66 * max(a, 0)) for x in 'LR']; b.feet(p, {l: b.out[l] * .22 * max(a, 0) for l in b.FEET})
    G, P = foe.fk(p); c = P['tail6'] + G['tail6'] @ (LN - J['tail6']); m1 = key(u, (0, 0), (.7, 0), (.95, 1), (1, 1)); an = TAU * u * 1.5; q = lerp(c + V(math.cos(an) * .26, math.sin(an) * .26, .10), c + V(-.02, .03, .165), m1); foe.place(p, 'moth', q, rz(math.degrees(an) * (1 - m1) + 120)); f_ = 58 * S_(u * 14) * (1 - m1) + 34 * m1; p.rot('mwL', 0, 0, -f_); p.rot('mwR', 0, 0, f_)      # the moth sits down on it at last
b.clip('death', 1.9, dead, False)
for n in ('attack2', 'tail_strike'): foe.when(b, n, 'sting')
foe.when(b, 'attack', 'clawR')
b.save(OUT)
