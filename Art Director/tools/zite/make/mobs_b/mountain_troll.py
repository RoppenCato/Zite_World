"""mountain_troll, Trollbridge Pass: a mountain that stood up. Snow on his peaks, two pines and a goat live on his shoulders, crystals in the cracks of him; the toll board of his bridge for an apron, a pine torn out by its roots for a club. 3.1 m."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zw import *; from rig import *; from man import *; from many import where, reach_to; from aid import *
from mathutils.bvhtree import BVHTree
OUT = args()[0]; SK, PA, DK, RK, RK2, SN, MO, MO2 = '#7f9cc6', '#c4d6ec', '#5c5fa6', '#8a72c4', '#b79be6', '#f4faff', '#4fae52', '#a6d84a'
m = Man(S=1.66, leg=.60, torso=1.20, arm=1.32, fore=1.40, shoulder=1.72, hip=1.35, neck=.28, head=1.35, thick=1.44, hand=1.92); J, S0 = m.J, m.S; HD = J['Head'] + V(0, -.20, -.10); sp2, sp1, B, HP = J['Spine2'], J['Spine1'], J['Spine'], J['Hips']; KH = 1.20; Z = lambda x, y, z: HD + V(x, y, z) * KH
m.bone('jaw', 'Head', Z(0, .02, .06), Z(0, -.30, -.02), .08); m.pair('lid', 'Head', Z(.108, -.215, .212), None); m.bone('beard', 'jaw', Z(0, -.24, -.06), Z(0, -.22, -.50), .06); m.bone('board', 'Hips', HP + V(0, -.36, .06), HP + V(0, -.42, -.50), .05)
GP = sp2 + V(.50, .02, .60)      # where the goat stands, brought down onto the ledge below
# ---- flesh: a boulder on two pillars
def more(f, m):
    f.ell(sp2 + V(0, .06, .10), (.56, .36, .36), .16); f.ell(B + V(0, -.05, .05), (.44, .38, .36), .16); [f.ell(J[s + 'Arm'] + V(.02 * x, 0, .02), (.25, .24, .25), .10) for s, x in (('Left', 1), ('Right', -1))]; [f.ell(lerp(J[s + 'ForeArm'], J[s + 'Hand'], .55), (.24, .155, .150), .08) for s in ('Left', 'Right')]; f.chain([sp2 + V(0, -.02, .20), HD + V(0, .10, .10)], [.30, .22], .10)
body = m.flesh(1900, SK, chest=1.05, belly=1.15, hips=1.12, arms=1.15, fore=1.35, legs=1.32, calf=1.34, muscle=1.0, hunch=.3, more=more, vox=.030); q, n = body.p, body.normals(); armx = np.abs(q[:, 0]) - J['LeftArm'][0]
dye(body, PA, ss(-.2, -.8, n[:, 1]) * ss(.42, .24, np.abs(q[:, 0])) * ss(HP[2] - .15, HP[2] + .1, q[:, 2]) * ss(sp2[2] + .22, sp2[2], q[:, 2])); spots(body, DK, 3, 3.6, .30, .05, ss(-.4, .3, n[:, 1]) * .6); dye(body, DK, ss(.15, 1.0, armx) * .45); dye(body, DK, ss(HP[2] - .1, .15, q[:, 2]) * .45); dye(body, MO, ss(.30, .75, n[:, 2] + .4 * (fbm(q[:, 0] * 3, q[:, 1] * 3, q[:, 2] * 3, 2) - .5)) * ss(sp2[2] - .1, sp2[2] + .15, q[:, 2]) * ss(.12, .0, armx) * .85); dye(body, '#54609f', np.exp(-((q - (B + V(0, -.46, .02))) ** 2).sum(1) / .0022) * .9)
W = m.wear(body, .05); parts = [(body, W)]; T = BVHTree.FromPolygons(body.p.tolist(), body.f.tolist())
def hit_(o, d): h = T.ray_cast(Vec(V(*o)), Vec(unit(d))); return np.array(h[0]) if h[0] is not None else np.asarray(o, float)
# ---- the mountain on his back: peaks of purple rock, snow on all that looks up
def crag(size, seed, a, r_=(0, 0, 0), b='Spine2', tris=200, much=.42, cuts=10, snow=SN):
    s = rock(size, seed, RK, tris, cuts, .06, snow, much, .30, vox=max(size) / 15, light=RK2, edge=40); parts.append((at(s, a, r_), b)); return s
C3 = sp2 + V(0, .12, .12); crag((.82, .74, 1.34), 3, sp2 + V(-.52, .12, .26), (10, 18, 0), tris=280, much=.40); crag((.52, .50, .80), 8, sp2 + V(-.92, .04, .16), (6, 42, 30), tris=150); crag((.60, .54, .92), 5, sp2 + V(-.06, .32, .34), (-16, 0, 40), tris=240, much=.40); led = crag((.96, .80, .62), 11, sp2 + V(.62, .08, .24), (2, -4, 0), tris=220, much=.34); crag((.50, .46, .56), 14, sp1 + V(-.22, .36, .04), (-46, 10, 0), 'Spine1', 150, .30); crag((.52, .44, .50), 17, sp1 + V(.26, .36, .0), (-50, -14, 20), 'Spine1', 150, .30)
crag((.34, .34, .40), 21, J['RightForeArm'] + V(-.18, .05, .10), (-20, -10, 0), 'RightForeArm', 110, .25); crag((.30, .30, .34), 24, J['LeftForeArm'] + V(.20, .06, .10), (-24, 14, 60), 'LeftForeArm', 110, .25); crag((.30, .26, .30), 27, J['LeftLeg'] + V(.02, -.13, -.02), (70, 0, 0), 'LeftLeg', 90, .1); crag((.30, .26, .30), 28, J['RightLeg'] + V(-.02, -.13, -.02), (70, 0, 40), 'RightLeg', 90, .1)
for c, a, r_, h, w, sd, b, cl in ((4, sp2 + V(.24, .40, .20), (-52, -16, 0), .42, .075, 2, 'Spine2', ('pink', 'magenta')), (3, J['RightForeArm'] + V(-.34, .02, .10), (-16, -8, 0), .30, .055, 5, 'RightForeArm', ('pink', 'lilac'))): parts.append((at(crystals(c, h, w, spread=.55, seed=sd, sides=5, cols=cl, a=.34), a, r_), b))
ROCKS = [k for k, _ in parts[1:7]]; RT = BVHTree.FromPolygons(fuse(ROCKS).p.tolist(), fuse(ROCKS).f.tolist())
def top_(x, y): h_ = RT.ray_cast(Vec(sp2 + V(x, y, 3)), Vec((0, 0, -1))); return np.array(h_[0]) - V(0, 0, .03) if h_[0] is not None else sp2 + V(x, y, .5)
def pine(h, w, seed):
    """a little fir: a stem and four skirts, each torn at its hem, snow on them"""
    L = [pipe([(0, 0, -.06), (0, 0, h * .4)], [h * .07, h * .05], 5, 2, 'bark')]
    for i in range(4): z = h * (.16 + .20 * i); r_ = w * (1 - .21 * i); c = turn([(r_, 0), (r_ * .60, h * .13), (.004, h * .32)], 8, 'pine', bump=lambda a, z_: 0 * a); g = c.p[:, 2] < .001; k = np.round(np.arctan2(c.p[:, 1], c.p[:, 0]) / TAU * 8).astype(int) % 2; c.p[g, 2] -= h * .07 * k[g]; c.p[g, :2] *= (1 - .20 * k[g])[:, None]; dye(c, SN, ss(.2, .9, c.p[:, 2] / (h * .32)) * .75 * (i % 2 == 0)); dye(c, '#1f6f6a', ss(.05, -.1, c.p[:, 2] / h) * .6); L.append(at(c, (0, 0, z), (0, 0, 21 * i)))
    return fuse(L)
parts += [(at(pine(.70, .23, 1), top_(-.42, .22), (-6, -8, 0)), 'Spine2'), (at(pine(.46, .165, 2), top_(-.86, .02), (4, -16, 40)), 'Spine2'), (at(pine(.38, .14, 3), top_(-.08, .42), (-14, 6, 10)), 'Spine2')]
# ---- the head: a cliff with a face, sunk between the shoulders
Z1 = lambda x, y, z: HD + V(x, y, z); n0_ = len(parts)
f = Field(HD - V(.42, .46, .30), HD + V(.42, .34, .52), .0195); f.ell(Z1(0, .02, .20), (.245, .23, .23)); f.ell(Z1(0, -.03, .32), (.20, .19, .12), .08); [f.ell(Z1(.155 * x, -.10, .10), (.10, .11, .10), .06) for x in (1, -1)]; f.limb(Z1(-.20, -.170, .300), Z1(.20, -.170, .290), .062, .062, .03); f.ell(Z1(.0, -.215, .315), (.08, .05, .05), .04); [f.ell(Z1(.105 * x, -.215, .212), (.070, .070, .054), .02, cut=True) for x in (1, -1)]; f.halve(2, HD[2] + .055, 1)
hd = blob(f, 760, SK); q = (hd.p - HD); spots(hd, DK, 5, 5, .28, .05, ss(.0, .1, q[:, 1]) * .5 + .12); dye(hd, PA, ss(-.12, -.22, q[:, 1]) * ss(.20, .12, q[:, 2]) * .6); dye(hd, MO, ss(.36, .42, q[:, 2]) * .9); dye(hd, DK, np.exp(-(((np.abs(q[:, 0]) - .105) / .07) ** 2 + ((q[:, 2] - .215) / .05) ** 2)) * ss(-.10, -.16, q[:, 1]) * .6)
f = Field(Z1(-.20, -.52, -.04), Z1(.20, -.08, .32), .0150); f.chain([Z1(0, -.21, .27), Z1(0, -.30, .20), Z1(.006, -.355, .115)], [.052, .070, .092], .04); [f.ell(Z1(.070 * x, -.31, .105), (.055, .058, .050), .03) for x in (1, -1)]; [f.ell(Z1(.042 * x, -.365, .035), (.024, .03, .024), .01, cut=True) for x in (1, -1)]; no = blob(f, 270, SK); dye(no, '#a08be0', ss(.2, .06, no.p[:, 2] - HD[2]) * .6); dye(no, '#ff9fc0', np.exp(-((no.p - Z1(0, -.45, .12)) ** 2).sum(1) / .010) * .55)
f = Field(Z1(-.40, -.46, -.26), Z1(.40, .20, .16), .0195); f.ell(Z1(0, -.06, -.03), (.235, .215, .115)); f.ell(Z1(0, -.18, -.04), (.170, .13, .095), .06); f.ell(Z1(0, -.15, .085), (.155, .16, .055), .015, cut=True); jw = blob(f, 400, SK); q = jw.p - HD; dye(jw, PA, ss(-.02, -.10, q[:, 2]) * .5); dye(jw, '#b8406f', ss(.035, .052, q[:, 2]) * ss(-.02, -.10, q[:, 1]))
tee = [at(box((.066 * k, .040, .085 * k), .014, 'cream'), Z1(x, -.265 + abs(x) * .45, .055 + .02 * k), (-6, 0, 22 * np.sign(x) * (abs(x) > .05))) for x, k in ((-.145, 1.25), (-.062, .8), (.020, .9), (.150, 1.05))]
eyes = [eye(Z1(.108 * x, -.215, .212), .060, (.10 * x, -1, -.05), 'amber', '#fff2c8', .36, 1, .20, DK, .16, True, .80) for x in (1, -1)]; brow = [at(rock((.19, .09, .075), 31 + i, RK, 60, 8, .08, MO, .55, .5, vox=.012), Z1(.118 * x, -.248, .292), (0, 10 * x, -14 * x)) for i, x in enumerate((1, -1))]
lids_ = []
for x, s in ((1, 'L'), (-1, 'R')): l_ = ball((0, 0, 0), .066, SK, 9, 6); l_.f = l_.f[(l_.p[l_.f][:, :, 2] > -.002).all(1)]; l_.n = None; lids_.append((at(l_, Z1(.108 * x, -.215, .212), R(-4, 0, 0)), 'lid' + s))
ear = [at(rock((.10, .13, .20), 41, SK, 70, 7, .2, None, vox=.014), Z1(.255 * x, .02, .10), (0, 24 * x, -20 * x)) for x in (1, -1)]
parts += [(hd, 'Head'), (no, 'Head'), (jw, 'jaw'), *[(t, 'jaw') for t in tee], *[(e, 'Head') for e in eyes + brow + ear], *lids_]
for i, (x, l, w, c) in enumerate(((-.15, .30, .10, MO), (-.075, .44, .115, MO2), (.0, .55, .125, MO), (.080, .42, .115, MO2), (.155, .28, .10, MO), (-.035, .38, .09, '#2f8f57'), (.045, .36, .09, '#2f8f57'))): y = -.265 + abs(x) * .5 + .03 * (i > 4) * -1; s = lock([Z1(x, y, -.055), Z1(x * 1.15, y - .045, -.055 - l * .35), Z1(x * 1.0 + .015, y - .01, -.055 - l * .7), Z1(x * .8, y + .03, -.055 - l)], [w * .7, w, w * .7, .012], [.05, .045, .035, .010], (0, -1, .1), c, None, 5, .3, 5); t = (HD[2] - .055 - s.p[:, 2]) / .5; parts.append((s, m.share(s, {'jaw': 1 - ss(.0, .5, t) + 1e-6, 'beard': ss(.0, .5, t)})))
for x in (-.05, .07): fl_ = petals(6, .055, .045, 'white', 30, 'yellow', None, .3, 1, .2, 3); parts.append((at(fl_, Z1(x, -.335, -.20 - x), aim((0, -1, .2))), 'beard'))
for k_, _ in parts[n0_:]: k_.p = HD + (k_.p - HD) * KH; k_.n = None      # the whole head a fifth larger
# ---- belt, the board of his bridge, a fell behind
rp = rope([HP + V(.475 * math.cos(a), .395 * math.sin(a) - .02, .10 + .02 * math.sin(3 * a)) for a in np.linspace(0, TAU, 17)], .046, 'rope', 6); parts.append((rp, 'Hips'))
bc = HP + V(0, -.43, -.20); pl = [at(plank((-.33 + .03 * (i % 2), 0, 0), (.33 - .02 * (i % 2), 0, 0), .185, .045, ('#d99a55', '#c9834a', '#e0a862')[i], (0, -1, 0), i, .012, 2, .02), bc + V(.01 * (i - 1), -.004 * i, .19 - .185 * i), (0, 3 * (i - 1), 0)) for i in range(3)]
coin = ring(.135, .040, '#fff0a0', 1, 16); cn = [at(copy(coin), bc + V(0, -.052, .02)), at(star(.085, 5, .46, '#ffd84a', 1), bc + V(0, -.054, .02))]; strp = [rope([HP + V(.24 * x, -.40, .10), HP + V(.25 * x, -.435, .0)], .022, 'rope', 5) for x in (1, -1)]; parts += [(k, 'board') for k in pl + cn + strp]
for i, a in enumerate((60, 95, 130, 180, 230, 265, 300)):
    r_ = math.radians(a); d = V(math.sin(r_), -math.cos(r_), 0); o = HP + d * V(.44, .37, 0) + V(0, -.02, .08); l = .46 + .05 * (i % 3); s = lock([o, o + d * .06 - V(0, 0, l * .4), o + d * .05 - V(0, 0, l * .8), o + d * .02 - V(0, 0, l)], [.24, .27, .20, .03], [.05, .05, .04, .02], d, ('#e0b46a', '#c98a52', '#f0cc86')[i % 3], None, 4, .2, 6); t = ss(HP[2] + .05, HP[2] - .4, s.p[:, 2]); sd = 'Left' if d[0] > .2 else 'Right' if d[0] < -.2 else None; parts.append((s, m.share(s, {'Hips': 1 - .55 * t, **({sd + 'UpLeg': .55 * t} if sd else {'LeftUpLeg': .27 * t, 'RightUpLeg': .27 * t})})))
# ---- hands, feet
for s in ('Left', 'Right'): h = m.hand(s, SK, True, 3, 1.0, None, 360); dye(h, DK, .30); parts.append((h, s + 'Hand')); F_ = m.foot(s, SK, 1.26, 3, '#cfc0ee', 330, long=1.0, wide=1.45); dye(F_, DK, .30); parts.append((F_, m.weigh(F_.p, [s + 'Foot', s + 'ToeBase'], .03)))
# ---- the club: a pine out of the ground, its roots still full of earth
cl = pipe([(0, 0, -.58), (.02, 0, -.2), (0, .01, .25), (-.03, 0, .75), (0, 0, 1.20), (.02, 0, 1.42)], [.062, .066, .078, .105, .150, .185], 8, 10, 'bark', bump=lambda t, a: .07 * np.sin(a * 3 + t * 9)); streaks(cl, '#c98a6a', 4, 2, 5, .42, .1, .6); dye(cl, 'palewood', ss(-.54, -.575, cl.p[:, 2])); f = Field((-.36, -.36, 1.12), (.36, .36, 1.86), .024); f.ell((0, 0, 1.45), (.20, .20, .19)); g = rng(4)
for i in range(7): a = i / 7 * TAU + g.uniform(-.2, .2); d = V(math.cos(a), math.sin(a), g.uniform(-.1, .7)); f.chain([V(0, 0, 1.46), V(0, 0, 1.46) + unit(d) * .20, V(0, 0, 1.46) + unit(d) * .30 + V(0, 0, .05)], [.09, .055, .022], .05)
rt = blob(f, 360, '#9a6a56', 1); spots(rt, MO, 6, 6, .45, .08, .9); dye(rt, '#6c4a78', ss(1.6, 1.3, rt.p[:, 2]) * .4); st_ = [at(rock((.11, .10, .10), 50 + i, RK2, 50, 7, vox=.013), V(0, 0, 1.45) + unit(V(math.cos(i * 2.2), math.sin(i * 2.2), .35)) * .19) for i in range(3)]; tw = [pipe([(.05 * x, y * .05, z), (.24 * x, y * .16, z + .10)], [.030, .018], 5, 2, 'bark') for x, y, z in ((1, .5, .62), (-1, -.4, .90))]
nd = [at(leaf(.22, .10, 'pine', .2, .3, 4, '#5fcf9a', .5), V(.24 * x, y * .16, z + .10), R(rx_, 0, rz_)) for x, y, z in ((1, .5, .62), (-1, -.4, .90)) for rx_, rz_ in ((20, 90 * x), (-10, 40 * x), (30, 140 * x))]; club = fuse([cl, rt, *st_, *tw, *nd]); parts.append((m.hold(club, 'Right'), 'RightHand'))
# ---- the goat
GP = top_(.62, .06) + V(0, 0, .03); G_ = lambda x, y, z: GP + V(x, y, z)
m.bone('goat', 'Spine2', GP, GP + V(0, 0, .3), .05); m.bone('goatH', 'goat', G_(0, -.17, .37), G_(0, -.30, .42), .03); f = Field(G_(-.16, -.40, -.02), G_(.16, .30, .66), .0125); f.ell(G_(0, .02, .29), (.092, .185, .098)); f.ell(G_(0, -.12, .32), (.080, .09, .095), .05); [f.chain([G_(.055 * x, y, .25), G_(.058 * x, y + .012, .13), G_(.058 * x, y - .004, .02)], [.038, .024, .026], .03) for x in (1, -1) for y in (-.11, .15)]; f.chain([G_(0, .18, .35), G_(0, .24, .40), G_(0, .245, .44)], [.03, .025, .012], .02); gb = blob(f, 330, '#fffaf0'); dye(gb, '#7a5a9a', ss(.055, .02, gb.p[:, 2] - GP[2])); dye(gb, '#ffd9b0', ss(.24, .17, gb.p[:, 2] - GP[2]) * .5)
f = Field(G_(-.14, -.42, .26), G_(.14, -.08, .60), .0098); f.chain([G_(0, -.14, .36), G_(0, -.205, .44)], [.062, .055], .03); f.chain([G_(0, -.20, .46), G_(0, -.275, .425), G_(0, -.315, .400)], [.056, .042, .034], .03); gh = blob(f, 200, '#fffaf0'); dye(gh, '#ffb0b8', np.exp(-((gh.p - G_(0, -.345, .405)) ** 2).sum(1) / .0006)); gx = [horn([G_(.026 * x, -.19, .50), G_(.045 * x, -.165, .565), G_(.062 * x, -.105, .60), G_(.075 * x, -.055, .575)], .021, 6, '#c9a27a', 7, .15) for x in (1, -1)] + [at(leaf(.10, .045, '#fff0e0', .1, .3, 3, '#ffb0b8'), G_(.045 * x, -.18, .475), R(0, 0, 100 * x) @ R(-14, 0, 0)) for x in (1, -1)] + [ball(G_(.040 * x, -.248, .462), .0125, 'ink', 6, 4) for x in (1, -1)] + [horn([G_(0, -.300, .372), G_(0, -.298, .33), G_(0, -.285, .285)], .020, 5, '#fff6e0', 3)]; bell = metal(turn([(.0, .0), (.032, .0), (.028, .022), (.016, .045), (.0, .052)], 8, 'gold'), 'gold'); parts += [(gb, 'goat'), (gh, 'goatH'), *[(k, 'goatH') for k in gx], (at(bell, G_(0, -.215, .275)), 'goat'), (pipe([G_(.055 * math.cos(a), -.165 + .062 * math.sin(a), .345 - .030 * math.sin(a) * -1) for a in np.linspace(0, TAU, 9)], .013, 5, 8, 'red', ends=(None, None)), 'goat')]
parts = [(s, w if not (isinstance(w, np.ndarray) and len(w) < len(m.order)) else np.concatenate([w, np.zeros((len(m.order) - len(w), w.shape[1]))])) for s, w in parts]
cost(parts); m.one(parts, reach=.24, rays=14); m.marks['mouth'] = ('jaw', tuple(Z(0, -.30, .06)))
# ================================================================ movements
S_ = lambda u, a=0: math.sin(TAU * (u + a)); hz = m.hold(ball((0, 0, 1), .001), 'Right').p.mean(0) - m.hold(ball((0, 0, 0), .001), 'Right').p.mean(0); CL = float(np.linalg.norm(hz)) * 1.62
def life(a=1.0, n=1, jaw=0.0, jump=0.0, more=None, goat=True):
    def f(u, p, s):
        p.rot('jaw', 3 + jaw + 2 * a * S_(u * n)); p.rot('beard', 4 * a * S_(u * n, -.2), 0, 4 * a * S_(u * n * .5 if n > 1 else u)); 
        if more: more(u, p, s)
        G, P = where(m, p); g = G['Hips']; tilt = math.degrees(math.atan2(-g[1, 2], g[2, 2])); p.rot('board', -.8 * tilt + 4 * a * S_(u * n * 2, .1)); l = p.R.get('lidL', None)
        if goat: g = G['Spine2']; up_ = unit(lerp(g @ V(0, 0, 1), V(0, 0, 1), .80)); j = jump(u) if callable(jump) else jump * abs(S_(u * n)); p.R['goat'] = g.T @ least(g @ V(0, 0, 1), up_) @ g; p.t['goat'] = g.T @ V(0, 0, j)
        p.rot('goatH', 6 * S_(u * n * 2) + 4, 14 * S_(u * n, .3) * min(a, 1))
    return f
def blink(p, k): p.rot('lidL', 70 * k); p.rot('lidR', 70 * k)
def drag(p, way=(-.50, -.60, 0), k=1.0, drop=None):
    """the club's root end lies on the ground, out that way from his hand"""
    G, P = where(m, p); h = P['RightHand'][2]; w = unit(V(way[0], way[1], 0)); z = float(np.clip((h - .20) / CL if drop is None else drop, -.95, .95)); w = unit(w * math.sqrt(1 - z * z) - V(0, 0, z)); c = G['RightHand'] @ hz; p.R['RightHand'] = p.R.get('RightHand', np.eye(3)) @ (G['RightHand'].T @ least(c, unit(lerp(unit(c), w, k))) @ G['RightHand'])
def idle_(u, p, s):
    """he breathes like a hill; the goat bleats, he turns his eyes to it, and shuts them again"""
    g = bump(u, .40, .50, .78); p.rot('Spine2', 2.2 * S_(u * 2)); p.rot('Spine1', 1.4 * S_(u * 2, -.06)); p.rot('Head', 2 * S_(u * 2, .1) - 6 * g, 34 * g, 8 * g); p.rot('Neck', 0, 8 * g); blink(p, .25 + .75 * max(bump(u, .10, .13, .17), bump(u, .70, .74, .80), bump(u, .84, .87, .90)) - .25 * g); p.rot('goatH', -26 * bump(u, .34, .40, .52), -30 * bump(u, .36, .44, .8)); p.swing('RightArm', 8); p.lift('RightArm', 6); drag(p)
m.nature = dict(crouch=.09, wide=.10, out=16, lean={'Hips': 4, 'Spine1': 5, 'Spine2': 7, 'Neck': -6, 'Head': -6})
m.lend('idle', 'idle', slow=.70, also=life(1, 2, more=idle_)); m.lend('walk', 'walk', slow=1.75, less=.85, also=life(1.6, 1, 2, .05, more=lambda u, p, s: (p.rot('Hips', 0, 0, 5 * S_(u)), p.rot('Head', 0, 0, -4 * S_(u)), blink(p, .15), p.rot('RightArm', 0), drag(p, (-.55, .80)))))
m.lend('run', 'jog', slow=1.30, also=life(2.2, 1, 6, .12, more=lambda u, p, s: (p.rot('Hips', 0, 0, 4 * S_(u)), drag(p, (-.5, -.5), .5, -.35))))
hop = lambda t, h=.35: (lambda u: h * bump(u, t, t + .10, t + .30))
chained(m, 'attack', [('swing_2h_a', .0, .22, .62), ('swing_2h_a', .22, .36, .20), ('swing_2h_a', .36, 1.06, .98)], .08, also=life(1.6, 1, 10, hop(.30, .18)))
chained(m, 'attack2', [('ground_cleave', .0, .34, .74), ('ground_cleave', .34, .50, .18), ('ground_cleave', .50, .72, .45), ('ground_cleave', .72, 1.20, .63)], .08, also=life(1.6, 1, 12, hop(.42, .30)))
m.lend('cast', 'roar', slow=1.45, also=life(2.0, 2, 0, more=lambda u, p, s: (p.rot('jaw', 30 * bump(u, .30, .42, .95)), p.rot('Head', 16 * bump(u, .30, .42, .95)))))
chained(m, 'slam', [('slam_2h', .0, .43, .62), ('slam_2h', .43, .62, .36), ('slam_2h', .62, .76, .17), ('slam_2h', .76, 1.10, .55), ('slam_2h', 1.10, 1.50, .55)], .08, also=life(1.8, 1, 8, hop(.48, .55), more=lambda u, p, s: p.rot('jaw', 24 * bump(u, .30, .46, .66))))
m.lend('hit', 'flinch', slow=1.25, less=.6, also=life(2, 1, 14, .10, more=lambda u, p, s: blink(p, bump(u, .02, .2, .7))))
def dead(u, p, s):
    """he goes over; the goat jumps clear and ends standing on top of him"""
    blink(p, ss(.55, .8, u)); p.rot('jaw', 10 * u)
m.lend('death', 'fall_dead', slow=1.45, also=life(.6, 1, 0, more=dead, goat=False))
m.ground('death', 'Hips', only=lambda u: u > .40)
# the goat's own way through his death: laid over the finished movement, in the world
Q, T_ = m.clips['death']; N = len(Q); ig = m.ix('goat'); par = 'Spine2'
def world(f):
    G, P = {}, {}
    for i, b in enumerate(m.order): a = m.bones[b][0]; G[b] = Q[f, i] if a is None else G[a] @ Q[f, i]; P[b] = m.head[b] + T_[f, i] if a is None else P[a] + G[a] @ (m.head[b] - m.head[a] + T_[f, i])
    return G, P
G, P = world(N - 1); o = [pw for s, k, W_ in m.parts for pw in [m.posed('death', N - 1)]][0]; wg = np.concatenate([W_ for _, _, W_ in m.parts], 1); mine = (wg[m.ix('goat')] + wg[m.ix('goatH')]) > .5; hips = o[(wg[m.ix('Spine')] + wg[m.ix('Hips')] + wg[m.ix('Spine1')] > .6) & ~mine]; top = hips[np.argsort(-hips[:, 2])[:12]].mean(0); print('   the goat ends at', np.round(top, 2)); start = world(0)[1]['goat']
for f in range(N):
    u = f / (N - 1); G, P = world(f); k = float(ss(.34, .74, u)); a = P[par] + G[par] @ (m.head['goat'] - m.head[par]); at_ = lerp(a, top - V(0, 0, .02), k) + V(0, 0, .75 * math.sin(math.pi * k) + .05 * bump(u, .74, .80, .86)); Gw = rz(40 * k); r0 = least(G[par] @ V(0, 0, 1), V(0, 0, 1)) @ G[par]; U, _, V_ = np.linalg.svd(r0 * (1 - k) + Gw * k); Q[f, ig] = G[par].T @ (U @ V_); T_[f, ig] = G[par].T @ (at_ - a)
beats(m, attack=.85, attack2=.92, slam=1.14); m.save(OUT)
