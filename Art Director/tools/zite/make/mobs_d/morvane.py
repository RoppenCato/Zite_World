"""morvane, the Hollow Archmage: a robe with nobody in it, a galaxy where the man was, stars for eyes, a beard of starlight, an orrery round the hood, and six great hands that fly: thunder above, fire in the middle, frost below."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from night import *
OUT = args()[0]; g = rng(8)
ROBE, DEEP, TRIM, INK, PORC, PSH = '#7a3fc4', '#40248a', 'gold', '#221a66', '#f1e6ff', '#a894e0'; NEB = ('#1d1a66', '#4a33b8', '#d84fd8', '#38b8f0'); DAWN = ('#06323c', '#0b7f80', '#2fe0b0', '#ffc65a')      # what looks out of the hood: another sky than the robe's, sea green and gold
B = {'root': (None, (0, 0, 0)), 'body': ('root', (0, .02, 2.05), (0, .02, 2.60), .42), 'chest': ('body', (0, .02, 2.60), (0, .03, 3.10), .44), 'head': ('chest', (0, -.02, 3.16), (0, -.05, 3.75), .30), 'peak': ('head', (0, .22, 3.86), (0, .62, 4.00), .10), 'beard1': ('head', (0, -.36, 3.14), (0, -.62, 2.76), .08), 'beard2': ('beard1', (0, -.62, 2.76), (0, -.66, 2.15), .06), 'galaxy': ('body', (0, -.30, 2.18)), 'orr1': ('head', (0, .02, 3.62)), 'orr2': ('head', (0, .02, 3.62))}
r = Rig(B); DIR = [-60, 0, 60, 120, 180, 240]
for i, a in enumerate(DIR): d = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0); r.bone('h%da' % i, 'body', d * [.42, .36, 0] + V(0, .02, 1.95), d * [.62, .55, 0] + V(0, .04, 1.15), .1); r.bone('h%db' % i, 'h%da' % i, d * [.62, .55, 0] + V(0, .04, 1.15), d * [.88, .80, 0] + V(0, .08, .30), .1)
for s, x in (('L', 1), ('R', -1)): r.bone('sh' + s, 'chest', (.34 * x, .03, 3.02), (.85 * x, .04, 2.95), .15)
HOME = {'1': V(1.42, -.10, 3.62), '2': V(1.72, -.50, 2.66), '3': V(1.30, -.74, 1.72)}; ELEM = {'1L': ('#ffd21c', '#fff3a8'), '1R': ('#86ee2c', '#e4ffb0'), '2L': ('#ff7a16', '#ffcf6a'), '2R': ('#f51e34', '#ffa08a'), '3L': ('#48d8ff', '#dcfaff'), '3R': ('#1f58ff', '#a8ccff')}      # thunder, fire, frost: a pair each, no two hands the same light
NAMES = [k + s for k in '123' for s in 'LR']
for n in NAMES: x = 1 if n[1] == 'L' else -1; c = HOME[n[0]] * [x, 1, 1]; r.bone('hand' + n, 'root', c, None); r.bone('fing' + n, 'hand' + n, c + V(0, -.02, .30), None); r.bone('ends' + n, 'fing' + n, c + V(0, -.02, .52), None); r.bone('thumb' + n, 'hand' + n, c + V(-.15 * x, -.05, .10), None)
L = []; add = lambda s, w: L.append((s, r.share(s, w) if isinstance(w, dict) else w))
def hem(s, z0=1.98, z1=1.15):
    """weights for what hangs: by height from body to a to b, by angle between two neighbours of the six"""
    p = s.p; a = np.degrees(np.arctan2(p[:, 1] - .04, p[:, 0])); W = np.zeros((len(r.order), len(p))); t = ss(z0 + .10, z0 - .30, p[:, 2]); q = ss(z1 + .28, z1 - .28, p[:, 2]); f = ((a + 60) % 360) / 60; i = np.floor(f).astype(int) % 6; k = f - np.floor(f); k = k * k * (3 - 2 * k); n = np.arange(len(p))
    for j, w in ((i, 1 - k), ((i + 1) % 6, k)):
        for m in range(6): sel = j == m; W[r.ix('h%da' % m), sel] += (w * t * (1 - q))[sel]; W[r.ix('h%db' % m), sel] += (w * t * q)[sel]
    W[r.ix('body')] += 1 - t; up_ = ss(2.45, 2.75, p[:, 2]); W[r.ix('chest')] += W[r.ix('body')] * up_; W[r.ix('body')] *= 1 - up_; return W
# what is in the robe: the night itself
core = loft(np.array([[(math.cos(a) * w * .84 * (1 + .05 * math.sin(a * 5 + z)), .03 + math.sin(a) * dp * .80 + cy, z) for a in np.arange(26) / 26 * TAU] for z, w, dp, cy in ((3.02, .30, .26, 0), (2.75, .48, .38, 0), (2.40, .50, .40, 0), (2.05, .46, .37, 0), (1.70, .52, .44, .01), (1.35, .60, .52, .02), (1.0, .68, .60, .03), (.65, .77, .69, .05), (.38, .83, .76, .06))]), INK, (False, V(0, .06, .55))); core = subdivide(core, 1); nebula(core, 4, 1.7, NEB, 1.0, .30, .58); cw = hem(core); add(core, cw); st = stars_on(core, 44, .060, '#fff6e0', .02, lambda P_, N_: ss(.15, .5, -N_[:, 1]) * ss(.4, .7, P_[:, 2]), 3); add(st, cw[:, st.root])
# the spiral that turns before his heart
gc = r.head['galaxy'];
def arm(a0, turns, r0, r1, w, col, tip, a):
    T = np.linspace(0, 1, 17); P = []; 
    for t in T: an = math.radians(a0 + 360 * turns * t); q = r0 + (r1 - r0) * t ** .8; wd = w * (.35 + .65 * math.sin(math.pi * min(1, t * .8 + .12))) * (1 - t * .55); u = V(math.cos(an), 0, math.sin(an)); P.append([u * (q - wd * .5), u * q + V(0, -.05 * (1 - t) - .015, 0), u * (q + wd * .5)])
    P = np.array(P); f = []
    for i in range(16):
        for k in range(2): z = i * 3 + k; f += [(z, z + 1, z + 4), (z, z + 4, z + 3)]
    s = paint_(Skin(P.reshape(-1, 3), f), col); t = np.repeat(T, 3); dye(s, tip, ss(.2, 1, t)); s.a[:] = a; return s
tilt = R(24, 0, 16); gal = fuse([arm(a, .62, .05, .50, .17, '#ffd0f4', '#c23ce0', .34) for a in (0, 180)] + [arm(a, .55, .06, .42, .10, '#a8e8ff', '#2f8fe8', .34) for a in (75, 255)] + [ball((0, 0, 0), (.10, .07, .10), '#ffe9a0', 10, 7)]); gal.a[:] = .34; gal = at(gal, gc, tilt); add(gal, 'galaxy'); GN = tilt @ V(0, 1, 0)
# the robe, open before, torn below
GROWS = [(3.08, .30, .27, 0, .03), (2.78, .54, .43, 0, .02), (2.42, .57, .46, 0, .02), (2.02, .54, .44, 0, .02), (1.55, .68, .58, 0, .03), (.95, .88, .78, 0, .05), (.26, 1.14, 1.04, 0, .10)]
gw = gown(GROWS, 47, 13, .075, ROBE, INK, .10, .40, 6, .03, open_=(-107, -73), sub=2); t = gw.v; xx = np.sign(gw.p[:, 0]) * ss(.22, .0, np.abs((gw.ang + 90 + 180) % 360 - 180) / 60) * ss(.18, .75, t) * .34; gw.p[:, 0] += xx; gw.n = None; edge_ = np.abs((gw.ang + 270) % 360 - 180); nearf = np.minimum(np.abs(gw.ang - gw.ang.min()), np.abs(gw.ang - gw.ang.max()))
dye(gw, DEEP, ss(.35, .95, t) * .65 * ~gw.inner); fold = np.sin(np.radians(gw.ang) * 13 + 6 + 1.2 * np.sin(np.radians(gw.ang) * 2 + 6)); dye(gw, '#a765ec', ss(.3, .95, fold) * .45 * ~gw.inner); dye(gw, TRIM, ss(10, 5, nearf) * .95 * (t < .97)); nebula(gw, 9, 1.6, NEB, gw.inner * 1.0, .45); glow(gw, '#c86bff', .30, ss(.94, 1, t)); W = hem(gw); add(gw, W); st = stars_on(gw, 40, .065, '#ffe48a', .10, lambda P_, N_: (~gw.inner) * ss(1.9, 1.5, P_[:, 2]) * ss(.45, .6, P_[:, 2]) * (nearf > 14), 6); add(st, W[:, st.root])
smk = []      # stardust runs out of the hem
for i in range(16): a = math.radians(-60 + i * 300 / 15); d = V(math.cos(a), math.sin(a), 0); o = d * [.92, .84, 0] + V(0, .08, .52); l = g.uniform(.35, .75); w = wisp([o, o + d * .10 + V(0, 0, -.18), o + d * .26 + V(.05, .04, -.30) , o + d * (.30 + l * .5) + V(.08, .10, -.30 - .1 * l)], .085, '#4a33b8', '#e070ff' if i % 3 else '#6fe0ff', .15, .7, 5, 6); add(w, hem(w))
belt = metal(at(turn([(.545, -.06), (.60, -.045), (.575, 0), (.60, .045), (.545, .06)], 26, 'gold', (1, .82)), (0, .02, 2.10)), 'gold'); p = belt.p; keep = ~((p[:, 1] < -.2) & (np.abs(p[:, 0]) < .24)); f_ = keep[belt.f].all(1); belt.f = belt.f[f_]; add(belt, 'body')
for x in (1, -1): c = metal(at(turn([(0, -.03), (.09, -.025), (.105, 0), (.06, .03), (0, .04)], 12, 'gold'), (.27 * x, -.395, 2.10), (90, 0, 0)), 'gold'); add(c, 'body'); add(glow(at(gem(.10, .045, 6, 'cyan', .4, .6, a=.1), (.27 * x, -.43, 2.10), (90, 0, 0)), None, .1), 'body')
stole = [cloth(np.array([[(x * (.20 + .02 * math.sin(t * 5) + .16 * t) + s * .075, -.47 - .03 * math.cos(t * 3) - .55 * max(0, t - .36) , 2.92 - 2.02 * t - (.10 if s == 0 else 0) * (t > .95)) for s in (-1, 0, 1)] for t in np.linspace(0, 1, 13)]), 'gold', .02, '#c98a2a') for x in (1, -1)]
for x, s in zip((1, -1), stole): t = np.clip((2.92 - s.p[:, 2]) / 2.02, 0, 1); cx = x * (.20 + .02 * np.sin(t * 5) + .16 * t); dye(s, '#3f2aa0', ss(.052, .040, np.abs(s.p[:, 0] - cx)) * ss(.98, .93, t)); add(s, hem(s)); [add(at(rune(i + (3 if x < 0 else 0), .15, .15, ('#6fe8ff', '#ffd86a')[i % 2], .08, .03), (x * (.20 + .02 * math.sin(t * 5) + .16 * t), -.49 - .03 * math.cos(t * 3) - .55 * max(0, t - .36), 2.92 - 2.02 * t), (-14 if t > .36 else 0, 0, 0)), hem(ball((x * .3, -.5, 2.92 - 2.02 * t), .05, n=9, m=5))[:, [0] * len(rune(i + (3 if x < 0 else 0), .15, .15).p)]) for i, t in enumerate((.12, .27, .42, .57, .72, .86))]
# the mantle: three tiers of pointed cloth, the shoulders like roofs
for j, (z, rx_, ry_, dz, n) in enumerate(((2.66, .92, .56, .40, 40), (2.86, .82, .50, .34, 40), (3.05, .66, .43, .28, 40))):
    mt = gown([(z + dz + .02, .20, .20, 0, .03), (z + dz * .55, rx_ * .62, ry_ * .78, 0, .03), (z + dz * .12, rx_ * .97, ry_ * 1.02, 0, .03), (z - .02, rx_ * 1.06, ry_ * 1.10, 0, .03)], n, 0, 0, (ROBE, '#8f50dc', '#a765ec')[j], INK, 0, 0, 3, .025, sub=2); pt = np.array([1.0, .1, -.45, .1])[np.arange(n) % 4]; mt.p[:, 2] -= np.tile(pt, len(mt.p) // n) * .13 * ss(.60, 1, mt.v); mt.p[:, 2] += ss(.45, 1.0, np.abs(mt.p[:, 0]) / rx_) * .20 * (1 - .2 * j); mt.n = None; dye(mt, DEEP, ss(.55, .1, mt.v) * .7); dye(mt, TRIM, ss(.84, .90, mt.v)); w = ss(.34, .70, np.abs(mt.p[:, 0])) * .7; wt = r.share(mt, {'chest': 1 - w, 'shL': w * (mt.p[:, 0] > 0), 'shR': w * (mt.p[:, 0] <= 0)}); add(mt, wt)
    if j < 2: st = stars_on(mt, 10, .055, '#ffe48a', .10, lambda P_, N_: (~mt.inner) * (mt.v > .5) * (mt.v < .75) * 1.0, 20 + j); add(st, wt[:, st.root])
for x in (1, -1):      # moons on the shoulders
    A_ = np.radians(np.linspace(-120, 120, 13)); o = np.array([(math.cos(a) * .24, math.sin(a) * .24) for a in A_] + [(math.cos(a) * .19 - .09 + .03, math.sin(a) * .205) for a in A_[::-1][1:-1]]); mn = metal(slab(o, .05, .016, 'gold', .012), 'gold'); add(at(mn, (.90 * x, .03, 3.32), (0, -90 - 18 * x if x > 0 else -90 + 18, 0)), 'sh' + ('L' if x > 0 else 'R')); add(glow(star(.09, '#fff2b0', .05, 4, .3, .5), None, .05) if 0 else at(star(.085, '#fff2b0', .05, 4, .3, .5), (.90 * x, -.02, 3.42), (90, 0, 0)), 'sh' + ('L' if x > 0 else 'R'))
# the hood: deep, its peak bent over behind; within it a sky, two stars look out
H = V(0, -.02, 3.16); f = Field(H + V(-.62, -.66, -.24), H + V(.62, .95, 1.20), .026); f.ell(H + V(0, .06, .40), (.40, .42, .47)); f.ell(H + V(0, .04, .02), (.44, .36, .22), .12); f.chain([H + V(0, .16, .72), H + V(0, .42, .92), H + V(.03, .72, .84), H + V(.05, .90, .62)], [.24, .155, .085, .028], .16); f.limb(H + V(0, -.36, .72), H + V(0, .1, .90), .06, .09, .08); f.ell(H + V(0, -.34, .33), (.285, .52, .37), .03, cut=True); hd = crisp(blob(f, 1900, ROBE, 1), 55); q = hd.p - H; ins = ss(1.06, .98, np.sqrt((q[:, 0] / .285) ** 2 + ((q[:, 1] + .34) / .52) ** 2 + ((q[:, 2] - .33) / .37) ** 2)); rim = ss(1.36, 1.24, np.sqrt((q[:, 0] / .285) ** 2 + ((q[:, 2] - .33) / .37) ** 2)) * ss(-.20, -.27, q[:, 1]) * (1 - ins); dye(hd, '#a765ec', ss(.3, 1, hd.n[:, 2]) * .5); dye(hd, DEEP, ss(.1, -.1, q[:, 2]) * .5); nebula(hd, 5, 2.6, DAWN, ins, .45); dye(hd, '#a765ec', rim * .6); RIM = [(x_, z_) for x_, z_ in ((math.cos(a) * .285 * 1.13, .33 + math.sin(a) * .37 * 1.10) for a in np.radians(np.linspace(-62, 242, 19)))]; RIM = [V(x_, q[np.hypot(q[:, 0] - x_, q[:, 2] - z_) < .075][:, 1].min() - .004, z_) + H for x_, z_ in RIM]; add(metal(pipe(RIM, .024, 6, 26, 'gold'), 'gold'), 'head'); t = ss(.30, .60, q[:, 1]) * ss(.45, .65, q[:, 2]); add(hd, {'head': 1 - t, 'peak': t})
face = ball(H + V(0, .06, .33), (.27, .24, .345), INK, 16, 11); nebula(face, 2, 3.2, DAWN, 1, .35, .56); add(face, 'head'); [add(at(star(.028 * k, '#ffffff', .0), H + V(x, -.168 + .5 * x * x, z), (90, 0, a)), 'head') for x, z, k, a in ((-.14, .56, 1, 0), (.17, .60, .8, 30), (.05, .62, 1.2, 10), (-.05, .20, .8, 0), (.15, .20, 1, 20), (.0, .50, .7, 0))]
for x in (1, -1): add(at(star(.120, '#ffe9a0', .10, 4, .34, .45), H + V(.118 * x, -.225, .355), (90, 0, 0), V(.82, .95, 1)), 'head'); add(at(star(.060, '#ffffff', .0, 4, .5, .5), H + V(.118 * x, -.262, .355), (90, 0, 0)), 'head'); br_ = lock([H + V(.03 * x, -.245, .43), H + V(.13 * x, -.250, .475), H + V(.25 * x, -.20, .52)], [.025, .05, .006], [.02, .025, .006], (0, -1, 0), '#c8f0ff', '#8f7cff', 5); br_.a[:] = .3; add(br_, 'head')
for i, (x, l, w) in enumerate(((0, 1.05, .12), (.10, .86, .10), (-.10, .90, .10), (.18, .62, .08), (-.18, .58, .08), (.05, .70, .09), (-.05, .74, .09))): o = H + V(x, -.22 + abs(x) * .3, .13 - abs(x) * .1); w = wisp([o, o + V(x * .3, -.24, -.12), o + V(x * .35, -.40, -.34 * l), o + V(x * .2 + .04 * math.sin(i * 2), -.42, -.70 * l), o + V(x * .25 - .06 * math.sin(i * 2), -.46, -1.12 * l)], w, '#9aa2e6', ('#a05cf4', '#48b8f0', '#f070d8')[i % 3], .42, .6, 6, 9, foot=.8, start=.25); w.a = np.minimum(w.a, .62); q = H[2] - w.p[:, 2]; a_, b_ = ss(.05, .30, q), ss(.40, .72, q); add(w, {'head': 1 - a_, 'beard1': a_ * (1 - b_), 'beard2': a_ * b_})
# the orrery
oc = r.head['orr1']; ORR = []
for k, (n, rad, tl, pl) in enumerate((('orr1', .86, R(18, 10, 0), ((0, .115, '#ff8a4a'), (150, .075, '#5fe0d8'))), ('orr2', .66, R(-34, 24, 0), ((200, .085, '#ffd84a'), (40, .055, '#ff7ac0'))))):
    rg = metal(crisp(hollow(turn([(rad - .022, -.022), (rad + .022, -.022), (rad + .022, .022), (rad - .022, .022), (rad - .022, -.022)], 44, 'gold')), 30), 'gold'); add(at(rg, oc, tl), n); ORR.append(tl @ V(0, 0, 1))
    for a, s, c in pl: q = tl @ V(math.cos(math.radians(a)) * rad, math.sin(math.radians(a)) * rad, 0) + oc; b_ = ball(q, s, c, 10, 7); b_.a[:] = .42; dye(b_, 'white', ss(.35, .9, np.sin((b_.p[:, 2] - q[2]) / s * 6)) * .3); add(b_, n)
    if k == 0: q = tl @ V(rad, 0, 0) + oc; sr = metal(at(hollow(turn([(.15, -.008), (.21, 0), (.15, .008)], 18, 'gold')), q, R(35, 20, 0)), 'gold'); add(sr, n)
# the hands: porcelain, hollow at the wrist, each with its own light
def hand_(n):
    x = 1 if n[1] == 'L' else -1; col, hot = ELEM[n]; f = Field(V(-.34, -.30, -.26), V(.34, .20, .86), .0155); f.ell((0, 0, .15), (.150, .062, .175)); f.limb((0, 0, .02), (0, 0, -.10), .080, .070, .05); f.ell((-.09, -.035, .10), (.06, .055, .10), .04); F_ = []
    for i, (fx, l) in enumerate(((-.108, .88), (-.038, 1.02), (.036, .97), (.104, .78))): a = V(fx, -.005, .27); e = [a, a + V(fx * .18, -.012, .20 * l), a + V(fx * .30, -.045, .36 * l), a + V(fx * .36, -.10, .50 * l)]; f.chain(e, [.040, .036, .031, .016], .018); [f.ell(q, (.041, .040, .036), .02) for q in e[1:3]]; F_.append(e)
    th = [V(-.10, -.03, .06), V(-.205, -.075, .16), V(-.255, -.105, .28), V(-.265, -.135, .385)]; f.chain(th, [.050, .042, .035, .016], .03); s = blob(f, 620, PORC); q = s.p; dye(s, PSH, ss(.1, -.8, s.normals()[:, 1] * -1) * .35); tip = np.maximum(ss(.44, .70, q[:, 2]), ss(.27, .39, q[:, 2]) * (q[:, 0] < -.19)); dye(s, col, .16 + .5 * ss(.30, .62, q[:, 2])); glow(s, col, .20, tip); z = q[:, 2]; ft = ss(.24, .32, z) * (q[:, 0] > -.165 - ss(.3, .5, z) * .03); en = ss(.45, .54, z) * ft; tt = ss(-.115, -.185, q[:, 0]) * ss(.05, .14, z) * (1 - ss(.24, .30, z) * (q[:, 0] > -.17)); w = {'hand': np.clip(1 - ft - tt * (1 - ft), 0, 1), 'fing': ft - en, 'ends': en, 'thumb': tt * (1 - ft)}
    o = [(s, w)]; j = at(gem(.10, .055, 6, col, .4, .6, a=.05), (0, -.052, .15), (90, 0, 0)); o.append((j, {'hand': 1})); ringm = metal(at(turn([(.066, -.012), (.082, 0), (.066, .012)], 12, 'gold', (1.7, .85)), (0, -.004, .15)), 'gold') if 0 else None
    cf = metal(crisp(turn([(.085, -.16), (.125, -.15), (.135, -.06), (.108, .0), (.120, .02), (.092, .035)], 14, 'gold', (1.05, .80)), 35), 'gold'); o.append((cf, {'hand': 1})); ho = turn([(.0, -.150), (.105, -.152)], 12, INK, (1.05, .80)); ho.a[:] = .3; o.append((ho, {'hand': 1}))
    for i in range(5): a = i / 5 * TAU; d = V(math.cos(a) * .10, math.sin(a) * .07, 0); w_ = wisp([d + V(0, 0, -.10), d * 1.25 + V(0, .02, -.26), d * 1.1 + V(.03, .06, -.44), d * .5 + V(.0, .13, -.58 - .1 * (i % 2))], .058, col, hot, .15, .5, 5, 5, foot=.95); o.append((w_, {'hand': 1}))
    for i, e in enumerate(F_[1:3]): o.append((metal(at(turn([(.036, -.014), (.050, 0), (.036, .014)], 9, 'gold'), lerp(e[0], e[1], .55)), 'gold'), {'fing': 1}))
    for e in F_ + [th]: c = horn([e[3] - unit(e[3] - e[2]) * .03, e[3] + V(0, -.02, .05), e[3] + V(0, -.05, .10)], .017, 5, hot, 3); c.a[:] = .1; o.append((c, {'thumb': 1} if e is th else {'ends': 1}))
    c = HOME[n[0]] * [x, 1, 1]
    for s, w in o: s = s if x > 0 else mirror(s); add(at(s, c), {k + n: v for k, v in w.items()})
for n in NAMES: hand_(n)
r.marks['orb_fire'] = ('hand2L', tuple(HOME['2'] + V(0, -.2, .2))); r.marks['orb_frost'] = ('hand3L', tuple(HOME['3'] + V(0, -.2, .2))); r.marks['orb_thunder'] = ('hand1L', tuple(HOME['1'] + V(0, -.2, .2))); r.marks['heart'] = ('body', tuple(gc))
r.one(L, reach=.34, sun=.30, low=.36, ground=None)
# ---------------------------------------------------------------- movements
REST = {'1L': (HOME['1'], (.25, -.05, 1), (-.25, -1, .1), .25), '2L': (HOME['2'], (.35, -.55, .75), (-.3, -.7, -.55), .35), '3L': (HOME['3'], (.25, -.95, .10), (-.35, .15, .9), .30)}
for k in '123': c, fd, pd, cu = REST[k + 'L']; REST[k + 'R'] = (c * [-1, 1, 1], V(-fd[0], fd[1], fd[2]), V(-pd[0], pd[1], pd[2]), cu)
F0 = frame2(V(0, 0, 1), V(0, -1, 0))
def hands(p, d, s, bob=1.0):
    """d: name -> (place, fingers, palm, curl 0 open .. 1 fist); a name '1' sets both of a pair, given for the left"""
    for i, n in enumerate(NAMES):
        x = 1 if n[1] == 'L' else -1; v = d.get(n); 
        if v is None and n[0] in d: c, fd, pd, cu = d[n[0]]; v = (np.asarray(c, float) * [x, 1, 1], np.asarray(fd, float) * [x, 1, 1], np.asarray(pd, float) * [x, 1, 1], cu)
        c, fd, pd, cu = v if v is not None else REST[n]; w = s * .30 + i * .17; o = V(.03 * S(w, .3), .03 * S(w, .6), .07 * S(w)) * bob; p.move('hand' + n, *(np.asarray(c, float) + o - r.head['hand' + n])); p.R['hand' + n] = frame2(np.asarray(fd, float), np.asarray(pd, float)) @ F0.T; f = 4 * S(w * 2); p.rot('fing' + n, 62 * cu + f); p.rot('ends' + n, 78 * cu + f); p.turn('thumb' + n, (.2, 0, 1), (40 * cu) * x)
def blend(a, b, t):
    o = {}
    for n in NAMES:
        g_ = lambda d: d.get(n) or ((lambda q: tuple(np.asarray(z, float) * ([1 if n[1] == 'L' else -1, 1, 1]) for z in q[:3]) + (q[3],))(d[n[0]]) if n[0] in d else REST[n]); u, v = g_(a), g_(b); o[n] = tuple(np.asarray(i, float) * (1 - t) + np.asarray(j, float) * t for i, j in zip(u, v))
    return o
def seq(u, K):
    """hand poses along keys, eased"""
    for (a, x), (b, y) in zip(K, K[1:]):
        if u <= b: t = np.clip((u - a) / max(1e-6, b - a), 0, 1); t = t * t * (3 - 2 * t); return blend(x, y, t)
    return K[-1][1]
def cloth_(p, s, n=None, back=0.0, flare=0.0, k=1.0, low=.8):
    """the hem's waves; back: how fast he goes (it trails), flare: blown outward (degrees)"""
    q = (lambda m, a=0: S(n * m, a)) if n is not None else (lambda m, a=0: S(s * .28 * m, a))
    for i, a in enumerate(DIR): d = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0); ax = np.cross(V(0, 0, -1), d); w = 5 * k * q(1, i * .17) + flare; p.turn('h%da' % i, ax, w); p.turn('h%db' % i, ax, 7 * k * q(1, i * .17 - .18) + flare * low); p.rot('h%da' % i, back * .42); p.rot('h%db' % i, back * .50)
    p.rot('beard1', 5 * k * q(1, .1) - back * .3, 4 * k * q(1, .35)); p.rot('beard2', 7 * k * q(1, -.08) - back * .3, 6 * k * q(1, .2)); p.rot('peak', 5 * q(1, .4) - back * .2, 6 * q(1, .6)); p.lift('shL', 3 * q(1, .2) + flare * .2); p.lift('shR', 3 * q(1, .25) + flare * .2)
def spin(p, u, turns=(1, -1), gt=1, extra=0.0): p.turn('orr1', ORR[0], u * 360 * turns[0] + extra); p.turn('orr2', ORR[1], u * 360 * turns[1] - extra); p.turn('galaxy', GN, -u * 360 * gt - extra); w = .012 * S((u * 360 + extra) / 360); p.move('orr1', 0, 0, w); p.move('orr2', 0, 0, -w)
def body(p, s, lean=0, up_=0, yaw=0, tw=0, hd=(0, 0, 0), bob=1.0, w=None): q = S(s * .25) if w is None else S(w); p.move('body', 0, 0, .30 + .07 * bob * q + up_); p.rot('body', lean * .6, yaw); p.rot('chest', lean * .4 + 1.5 * q, tw); p.rot('head', *hd)
def idle(u, p): s = u * 8.0; body(p, 0, 4, w=u * 2, hd=(4 + 3 * S(u, .3), 14 * S(u), 7 * S(u, .15))); cloth_(p, 0, u * 2); spin(p, u, (1, -1), 1); hands(p, {}, 0, 0); [(p.move('hand' + n, 0, 0, .08 * S(u * 2, i * .16)), p.rot('fing' + n, 9 * S(u * 2, i * .23)), p.rot('hand' + n, 5 * S(u, i * .2), 6 * S(u, i * .3))) for i, n in enumerate(NAMES)]
r.clip('idle', 8.0, idle)
def glide_(fast):
    def f(u, p):
        body(p, 0, 12 if not fast else 27, w=u, hd=(-8 if not fast else -18, 3 * S(u), 0)); cloth_(p, 0, u, 14 if not fast else 34); spin(p, u, (1, -1), 1); D = {}; b = .28 if not fast else .85
        for k in '123': c, fd, pd, cu = REST[k + 'L']; D[k] = (c + V(-.12, b * (1 if k != '3' else .8), 0), np.asarray(fd) * (1 - .8 * fast) + V(.2, .7, -.4) * fast * .9 + (V(0, -.4, 0) if not fast else 0), pd, cu)
        hands(p, D, 0, 0); [(p.move('hand' + n, 0, .05 * S(u, i * .16), .07 * S(u, i * .16)), p.rot('fing' + n, 8 * S(u, i * .23))) for i, n in enumerate(NAMES)]
    return f
r.clip('walk', 2.4, glide_(0)); r.clip('run', 1.4, glide_(1))
def do(name, secs, K, bodyk, flare=(), also=None, st=0):
    """K: keys of hand poses; bodyk: keys of (lean, up, yaw, twist, head pitch, head yaw)"""
    def f(u, p): s = st + u * secs; q = glide(u, *bodyk); body(p, s, q[0], q[1], q[2], q[3], (q[4], q[5], 0)); fl = key(u, *flare) if flare else 0; cloth_(p, s, None, 0, fl, 1 + abs(fl) * .03); spin(p, 0, extra=key(u, (0, 0), (1, 1)) * 360 + 0); hands(p, seq(u, K), s * (1 if 0 < u < 1 else 1), bump(u, 0, .5, 1) + .0); also and also(u, p, s)
    r.clip(name, secs, f, False)
Z0 = (0, V(4, 0, 0, 0, 4, 0)); Z1 = (1, V(4, 0, 0, 0, 4, 0))
# attack: the right middle hand rakes down across; attack2: the upper two clap together before him
do('attack', 1.5, [(0, {}), (.28, {'2R': (V(-1.55, .10, 3.55), V(-.2, .35, 1), V(.2, -1, .3), .25), '2L': (HOME['2'] + V(.1, .25, 0), REST['2L'][1], REST['2L'][2], .5)}), (.38, {'2R': (V(-1.0, -1.3, 3.2), V(.1, -.8, .8), V(.3, -.7, -.7), .2)}), (.47, {'2R': (V(.15, -2.05, 1.35), V(.55, -.75, -.6), V(.5, .1, -1), .4)}), (.60, {'2R': (V(.65, -1.75, 1.05), V(.8, -.3, -.6), V(.3, .4, -1), .6)}), (1, {})], [Z0, (.28, V(-6, .10, -14, -14, 0, 18)), (.47, V(20, -.10, 12, 16, -4, -12)), (.62, V(14, -.05, 10, 10, 0, -8)), Z1])
do('attack2', 1.6, [(0, {}), (.32, {'1': (V(2.15, -.30, 3.1), V(.35, -.5, 1), V(-1, -.4, 0), .1), '2': (V(1.95, -.2, 2.5), V(.4, -.5, .7), V(-1, -.4, 0), .3)}), (.46, {'1': (V(.10, -1.75, 2.35), V(0, -.75, .8), V(-1, 0, 0), .0), '2': (V(1.35, -.7, 2.4), V(.1, -.6, .7), V(-1, -.3, 0), .3)}), (.60, {'1': (V(.13, -1.70, 2.35), V(0, -.75, .8), V(-1, 0, 0), .1)}), (1, {})], [Z0, (.32, V(-8, .12, 0, 0, -6, 0)), (.46, V(16, -.06, 0, 0, 0, 0)), (.60, V(12, -.03, 0, 0, 0, 0)), Z1], [(0, 0), (.44, 0), (.50, 16), (1, 0)])
do('cast', 2.4, [(0, {}), (.30, {'1': (V(1.25, -.35, 4.05), V(.1, -.1, 1), V(-.5, -.8, 0), .2), '2': (V(1.75, -.55, 3.1), V(.5, -.3, 1), V(-.6, -.8, 0), .2), '3': (V(1.55, -.75, 2.1), V(.6, -.5, .7), V(-.6, -.6, .5), .2)}), (.62, {'1': (V(1.1, -.45, 4.15), V(-.1, -.2, 1), V(-.6, -.8, 0), .35), '2': (V(1.6, -.65, 3.2), V(.3, -.4, 1), V(-.7, -.8, 0), .35), '3': (V(1.4, -.85, 2.2), V(.4, -.6, .7), V(-.6, -.6, .5), .35)}), (.72, {'1': (V(.75, -1.75, 3.0), V(.15, -.4, 1), V(0, -1, 0), 0), '2': (V(1.05, -1.85, 2.35), V(.3, -.3, 1), V(0, -1, 0), 0), '3': (V(.70, -1.85, 1.7), V(.3, -.3, .9), V(0, -1, 0), 0)}), (.84, {'1': (V(.75, -1.65, 3.0), V(.15, -.4, 1), V(0, -1, 0), 0), '2': (V(1.05, -1.75, 2.35), V(.3, -.3, 1), V(0, -1, 0), 0), '3': (V(.70, -1.75, 1.7), V(.3, -.3, .9), V(0, -1, 0), 0)}), (1, {})], [Z0, (.30, V(-10, .22, 0, 0, -8, 0)), (.62, V(-12, .28, 0, 0, -10, 0)), (.72, V(16, .02, 0, 0, 0, 0)), Z1], [(0, 0), (.6, 10), (.72, 24), (1, 0)])
ASIDE = lambda k, up_=0.0: (HOME[k] + V(.25, .45, up_), V(.3, .1, 1 if k != '3' else -.6), V(-.3, -1, 0), .7)
# fire: the middle hands make a cup, lift it, and throw it open
do('fire_turn', 2.6, [(0, {}), (.20, {'1': ASIDE('1'), '3': ASIDE('3'), '2': (V(.26, -1.10, 2.10), V(-.25, -.9, .25), V(-.35, 0, 1), .45)}), (.52, {'1': ASIDE('1'), '3': ASIDE('3'), '2': (V(.30, -1.00, 3.05), V(-.2, -.8, .5), V(-.35, 0, 1), .40)}), (.64, {'1': ASIDE('1'), '3': ASIDE('3'), '2': (V(.75, -2.0, 2.45), V(.45, -1, .2), V(0, -.35, -1), .0)}), (.80, {'1': ASIDE('1'), '3': ASIDE('3'), '2': (V(1.20, -1.85, 2.35), V(.8, -.8, .1), V(0, -.3, -1), .05)}), (1, {})], [Z0, (.20, V(10, -.05, 0, 0, 14, 0)), (.52, V(-12, .25, 0, 0, -6, 0)), (.64, V(20, .0, 0, 0, -6, 0)), (.80, V(14, 0, 0, 0, -4, 0)), Z1], [(0, 0), (.56, 0), (.66, 18), (1, 0)])
# frost: the lower hands sink and press the ground, palms down, then rise
do('frost_turn', 2.6, [(0, {}), (.26, {'1': ASIDE('1'), '2': ASIDE('2'), '3': (V(1.05, -1.0, 2.75), V(.35, -.8, .5), V(0, -.4, -1), .15)}), (.46, {'1': ASIDE('1', .2), '2': ASIDE('2', .2), '3': (V(1.15, -1.25, 2.9), V(.35, -.8, .6), V(0, -.4, -1), .1)}), (.58, {'1': ASIDE('1', -.3), '2': ASIDE('2', -.3), '3': (V(1.05, -1.55, .28), V(.35, -1, .05), V(0, 0, -1), .0)}), (.80, {'1': ASIDE('1', -.3), '2': ASIDE('2', -.3), '3': (V(1.10, -1.60, .24), V(.4, -1, .05), V(0, 0, -1), .0)}), (1, {})], [Z0, (.26, V(-6, .15, 0, 0, 0, 0)), (.46, V(-10, .30, 0, 0, -6, 0)), (.58, V(24, -.20, 0, 0, 10, 0)), (.80, V(20, -.18, 0, 0, 10, 0)), Z1], [(0, 0), (.50, -4), (.62, 26), (1, 0)])
# thunder: the upper hands point at the sky, and bring it down
do('thunder_turn', 2.6, [(0, {}), (.24, {'2': ASIDE('2'), '3': ASIDE('3'), '1': (V(.95, -.35, 4.55), V(-.12, -.05, 1), V(-1, -.2, 0), .15)}), (.52, {'2': ASIDE('2'), '3': ASIDE('3'), '1': (V(.62, -.35, 4.80), V(-.25, -.05, 1), V(-1, -.2, 0), .15)}), (.63, {'2': ASIDE('2'), '3': ASIDE('3'), '1': (V(.62, -1.95, 2.2), V(.0, -1, -.45), V(-.2, .3, -1), .1)}), (.80, {'2': ASIDE('2'), '3': ASIDE('3'), '1': (V(.68, -1.85, 2.2), V(.1, -1, -.4), V(-.2, .3, -1), .2)}), (1, {})], [Z0, (.24, V(-12, .15, 0, 0, -18, 0)), (.52, V(-18, .35, 0, 0, -24, 0)), (.63, V(20, -.05, 0, 0, 4, 0)), (.80, V(14, 0, 0, 0, 4, 0)), Z1], [(0, 0), (.5, 8), (.64, 22), (1, 0)])
def six(u, p):
    """the six hands stand round him like the spokes of a wheel, palms outward, each throwing its own light; goes round"""
    s = u * 4.0; body(p, 0, 2, .20, w=u * 2, hd=(-16 + 2 * S(u), 8 * S(u, .2), 0)); cloth_(p, 0, u * 2, flare=13 + 3 * S(u * 2)); spin(p, u, (2, -2), 2); D = {}
    for i, n in enumerate(('1L', '2L', '3L', '3R', '2R', '1R')): d = V(math.sin(math.radians(30 + 60 * i)), -math.cos(math.radians(30 + 60 * i)), 0); D[n] = (d * (1.85 + .10 * S(u * 2, i / 6)) + V(0, .05, 2.45 + .10 * S(u, i / 6)), V(0, 0, 1) - d * .25, d, .04 + .05 * S(u * 4, i / 6))
    hands(p, D, 0, 0)
r.clip('six_hands', 4.0, six)
do('hit', .7, [(0, {}), (.25, {k: (HOME[k] + V(.35, .35, .10), REST[k + 'L'][1], REST[k + 'L'][2], .1) for k in '123'}), (1, {})], [Z0, (.25, V(-16, .06, 10, 12, -14, 16)), Z1], [(0, 0), (.25, 14), (1, 0)])
def death(u, p):
    """the hands clutch at the heart, fall one after another; the robe sinks empty"""
    s = u * 4.0; a = key(u, (0, 0), (.18, 1), (.34, 1), (.40, 0), (1, 0)); d = float(ss(.36, .74, u)); body(p, s, 4 + 16 * a - 8 * d, -(2.0) * d ** 1.4 - .1 * a, 0, 14 * S(u * 7) * a * .5, (22 * a + 40 * d, 10 * S(u * 6) * a, 16 * d), 1 - d); cloth_(p, s, None, 0, 64 * d ** 1.2 + 6 * a, 1 - .8 * d, .8 - .64 * d); p.rot('chest', 6 * d); p.rot('beard1', -34 * d); p.rot('beard2', -30 * d); spin(p, 0, extra=360 * u * (1 - d) + 300 * d); D = {}
    p.move('orr1', .5 * d * 0, 0, -.42 * d); p.move('orr2', 0, 0, -.40 * d)
    for i, n in enumerate(NAMES):
        x = 1 if n[1] == 'L' else -1; c, fd, pd, cu = REST[n]; k = (3 - int(n[0])); clutch = (V((.30 + .10 * k) * x, -.85 - .1 * k, 2.0 + .32 * k), V(-.7 * x, .1, .5), V(-.2 * x, 1, 0), .6); t0 = .38 + .055 * ((i * 5) % 6); f = float(np.clip((u - t0) / .20, 0, 1)) ** 2; g_ = (V(x * (1.05 + .38 * ((i * 7) % 3)), -1.0 + .55 * ((i * 5) % 4) - .3, .11), V(x * .5 + .3 * math.sin(i), -1 + .4 * i % 1, .02), V(.1, .05, 1 if i % 2 else -1), .75 if i % 2 else .2); q = tuple(np.asarray(A) * (1 - a) + np.asarray(C_) * a for A, C_ in zip((c, fd, pd, cu), clutch)) if u < t0 else tuple(np.asarray(A) * (1 - f) + np.asarray(C_) * f for A, C_ in zip(tuple(np.asarray(A) * (1 - a) + np.asarray(C__) * a for A, C__ in zip((c, fd, pd, cu), clutch)), g_)); D[n] = q
    hands(p, D, s, 1 - d)
r.clip('death', 4.0, death, False)
r.save(OUT)
