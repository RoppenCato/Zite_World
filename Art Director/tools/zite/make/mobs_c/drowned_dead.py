"""drowned_dead: a heap of bones out of the water, hung with weed, green light behind the ribs and a goldfish that lives there. A broken oar for a club."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
OUT = args()[0]
m = Man(S=.98, leg=.90, torso=1.0, arm=1.16, shoulder=1.12, neck=.70, head=1.75, thick=1.0, hand=1.6)
J, S = m.J, m.S; H = J['Head'] + V(0, -.03, -.01); Z = lambda x, y, z: H + V(x, y, z); BO, WET, WE = '#e6dfae', '#4f9f98', '#2f8a52'
m.bone('jaw', 'Head', Z(0, .0, .05), Z(0, -.13, -.03), .04); C0 = lerp(J['Spine1'], J['Spine2'], .55) + V(0, -.02, .0); m.bone('fish', 'Spine1', C0, C0 + V(0, -.02, .05), .05)
def wet(s, k=1.0): q = s.p; n = noise(q[:, 0] * 14, q[:, 1] * 14, q[:, 2] * 9); dye(s, WET, ss(.50, .68, n) * .65 * k); return s
bones = []
A = lambda *q: bones.append(q)
for q in backbone(m, .036, BO, n=10, y=.045, bulge=.05): A(*q)
for q in ribs(m, C0 + V(0, .0, .0),   .225, .185, .40, 6, .0205, BO, broken=((3, -1),)): A(*q)
f = Field(J['Hips'] - .26, J['Hips'] + .24, .013); [f.chain([J['Hips'] + V(.03 * x, .06, .02), J['Hips'] + V(.15 * x, .02, .09), J['Hips'] + V(.15 * x, -.05, .0), J['Hips'] + V(.03 * x, -.075, -.075)], [.045, .042, .040, .030], .03) for x in (1, -1)]; f.ell(J['Hips'] + V(0, .06, .01), (.055, .045, .075), .03); A(blob(f, 420, BO), 'Hips')
for s, x in (('Left', 1), ('Right', -1)):
    A(longbone(J['Spine2'] + V(.02 * x, -.10, .11), J[s + 'Arm'] + V(-.01 * x, -.01, .03), .021, BO, 80), s + 'Shoulder'); f = Field(J[s + 'Arm'] - .22, J[s + 'Arm'] + .22, .012); f.ell(J[s + 'Arm'] + V(-.055 * x, .085, -.05), (.065, .020, .105), 0, R(0, 14 * x, 10 * x)); A(blob(f, 90, BO), s + 'Shoulder')
    A(longbone(J[s + 'Arm'] + V(.01 * x, 0, 0), J[s + 'ForeArm'] - V(.02 * x, 0, 0), .030, BO, 150), s + 'Arm'); a, b = J[s + 'ForeArm'] + V(.02 * x, 0, 0), J[s + 'Hand'] - V(.01 * x, 0, 0); A(longbone(a + V(0, -.013, .006), b + V(0, -.018, 0), .020, BO, 100), s + 'ForeArm'); A(longbone(a + V(0, .02, -.004), b + V(0, .018, 0), .016, BO, 90), s + 'ForeArm')
    A(longbone(J[s + 'UpLeg'] + V(.02 * x, 0, .0), J[s + 'Leg'] + V(0, 0, .025), .036, BO, 160), s + 'UpLeg'); A(ball(J[s + 'Leg'] + V(0, -.035, 0), (.038, .026, .042), BO, 7, 5), s + 'Leg'); a, b = J[s + 'Leg'] - V(0, 0, .03), J[s + 'Foot'] + V(0, 0, .02); A(longbone(a + V(-.008 * x, -.005, 0), b + V(-.008 * x, 0, 0), .028, BO, 130), s + 'Leg'); A(longbone(a + V(.028 * x, .018, -.02), b + V(.024 * x, .012, 0), .015, BO, 80), s + 'Leg')
    h = m.hand(s, BO, s == 'Right', 4, 1.0, '#fff2c8' if s == 'Left' else None, 420, 1.35, .05); A(h, s + 'Hand'); k = m.foot(s, BO, 1.12, 4, None, 330, 1.12, 1.1); A(k, m.weigh(k.p, [s + 'Foot', s + 'ToeBase'], .012))
bones = [(wet(k), w) for k, w in bones]
# the skull: broad above, hollow below; one tooth is gold
f = Field(H - V(.24, .26, .22), H + V(.24, .26, .36), .0105); f.ell(Z(0, .02, .185), (.160, .165, .150)); f.ell(Z(0, -.09, .09), (.108, .075, .075), .05); [f.ell(Z(.092 * x, -.085, .098), (.036, .045, .026), .025) for x in (1, -1)]; [f.limb(Z(.025 * x, -.150, .195), Z(.125 * x, -.105, .215), .024, .020, .02) for x in (1, -1)]
[f.ell(Z(.066 * x, -.150, .145), (.049, .06, .048 - .006 * x), .012, cut=True) for x in (1, -1)]; [f.limb(Z(.012 * x, -.18, .075), Z(.004 * x, -.18, .108), .013, .007, .006, cut=True) for x in (1, -1)]; f.halve(2, H[2] + .030, 1); sk = blob(f, 1050, BO); q = sk.p - H; hol = np.maximum(*[np.exp(-(((q[:, 0] - .066 * x) / .040) ** 2 + ((q[:, 2] - .145) / .040) ** 2) ** 2) for x in (1, -1)]) * ss(-.165, -.13, q[:, 1]) * ss(-.0, -.03, q[:, 1]); dye(sk, '#1f4a4a', hol); dye(sk, '#1f4a4a', ((np.abs(q[:, 0]) < .017) & (np.abs(q[:, 2] - .09) < .022) & (q[:, 1] < -.13)) * .9); wet(sk, .8); dye(sk, WET, ss(.12, .30, q[:, 2]) * .35)
eye_ = [(glow(ball(Z(.066 * x, -.128, .145), (.030, .022, .030), '#3dff7a', 8, 6), None, .25), 'Head') for x in (1, -1)]; teeth = [(at(box((.022, .020, .036 if i != 1 else .028), .006, 'gold' if i == 3 else '#fff6d8'), Z(-.062 + .025 * i, -.155 + .30 * abs(-.062 + .025 * i) ** 1.4 * 3, .026), (0, 0, 60 * (-.062 + .025 * i) * 8)), 'Head') for i in range(6)]
f = Field(H - V(.20, .24, .16), H + V(.20, .14, .14), .0105); f.chain([Z(.100, .0, .075), Z(.092, -.03, -.01), Z(.055, -.125, -.040), Z(0, -.155, -.042), Z(-.055, -.125, -.040), Z(-.092, -.03, -.01), Z(-.100, .0, .075)], [.018, .026, .028, .031, .028, .026, .018], .015); jaw = wet(blob(f, 360, BO)); low = [(at(box((.022, .018, .030), .005, '#fff6d8'), Z(x, -.150 + 3 * abs(x) ** 1.4 * .3, -.008)), 'jaw') for x in (-.045, -.018, .012, .040)]
# the light, the fish that swims round it
heart = glow(ball(C0 + V(0, .02, .0), (.120, .095, .150), '#58f04e', 11, 8, .16, 2), None, .06); f = Field(C0 - V(.10, .24, .09), C0 + V(.10, .06, .09), .0075); f.ell(C0 + V(0, -.140, .0), (.024, .052, .036)); f.limb(C0 + V(0, -.095, 0), C0 + V(0, -.075, 0), .015, .010, .012); goldy = blob(f, 150, 'orange'); fin = [leaf(.055, .055, 'yellow', 0, .1, 2, 'coral') for _ in range(2)]; goldy = fuse([goldy, at(fin[0], C0 + V(0, -.08, .004), R(0, 90, 0) @ R(150, 0, 0)), at(fin[1], C0 + V(0, -.08, -.004), R(0, 90, 0) @ R(-150, 0, 0)), at(leaf(.05, .05, 'coral', 0, .1, 2), C0 + V(0, -.13, .030), R(0, 90, 0) @ R(105, 0, 0)), *[ball(C0 + V(.022 * x, -.172, .010), .010, 'ink', 5, 4) for x in (1, -1)]]); goldy = glow(goldy, None, .5); goldy = at(goldy, C0 * 0 + (C0 - R(0, 0, 90) @ C0), R(0, 0, 90)); 
# weed: hair, shoulders, wrists, hips; a star of the sea over one brow; shells
we = []; g = rng(11)
def hang(o, l, w, b, d=(0, 0, -1), up=(0, -1, 0), c=WE, t='leaf2', sd=0): s = weed(o, l, w, c, t, 0, sd, d, up); we.append((s, b))
for i, a in enumerate(np.linspace(-104, 104, 9)): r = math.radians(a + 180); d = V(math.sin(r), -math.cos(r), 0); hang(Z(0, .03, .30) + d * V(.075, .085, 0), .36 + .12 * (i % 3) , .070, 'Head', unit(d * .52 + V(0, 0, -1)), d, (WE, '#3f9f4a', '#256f5c')[i % 3], 'leaf2', i)
cap = ball(Z(0, .035, .235), (.152, .155, .115), WE, 12, 6, .10, 4); we.append((cap, 'Head'))
for x, s in ((1, 'Left'), (-1, 'Right')):
    for k in range(4): hang(J[s + 'Arm'] + V((-.10 + .055 * k) * x, .02 - .07 * (k % 2), .045), .34 - .05 * k + .08 * (k % 2), .075, s + 'Arm' if k > 1 else s + 'Shoulder', (0, .1, -1), (0, -1 if k % 2 else 1, .2), (WE, '#3f9f4a')[k % 2], 'leaf2', 20 + k + 5 * x)
    for k in range(3): hang(lerp(J[s + 'ForeArm'], J[s + 'Hand'], .35 + .28 * k), .20 + .07 * (k % 2), .06, s + 'ForeArm', (0, 0, -1), (0, -1, 0), '#3f9f4a', 'leaf2', 40 + k + 3 * x)
for i, a in enumerate((-70, -35, 30, 65, 110, 150, 195, 240)): r = math.radians(a); d = V(math.sin(r), -math.cos(r), 0); hang(J['Hips'] + d * V(.150, .115, 0) + V(0, 0, .065), .40 + .10 * (i % 2), .085, 'hips?' , unit(d * .12 + V(0, 0, -1)), d, ('#256f5c', '#2a5f8a', WE)[i % 3], 'leaf2', 60 + i)
star = at(fuse([horn([(0, 0, .012), V(math.cos(a), math.sin(a), .0) * .045 + V(0, 0, .010), V(math.cos(a), math.sin(a), -.1) * .085], .026, 6, 'coral', 4, .3, flat=.6) for a in np.arange(5) / 5 * TAU + .3] + [ball((0, 0, .008), (.030, .030, .018), 'coral', 8, 5)]), Z(.110, -.095, .262), aim(V(.75, -.75, .5))); dye(star, 'yellow', ss(.05, .0, np.linalg.norm(star.p - Z(.110, -.095, .262), axis=1)) * .7)
barn = [(at(turn([(.030 * k, 0), (.024 * k, .022 * k), (.013 * k, .030 * k), (.010 * k, .018 * k)], 7, 'linen'), o, aim(d)), b) for k, o, d, b in ((1.3, J['RightArm'] + V(-.02, -.02, .055), V(-.3, -.3, 1), 'RightShoulder'), (1.0, J['RightArm'] + V(.035, -.035, .050), V(0, -.5, 1), 'RightShoulder'), (.9, J['RightArm'] + V(-.065, .0, .04), V(-1, 0, .7), 'RightArm'), (1.1, Z(-.10, .06, .29), V(-.5, .3, 1), 'Head'), (.8, Z(-.125, .02, .26), V(-1, .0, .7), 'Head'))]
# the rope he was sunk with
rope_ = rope([J['Hips'] + V(.15 * math.sin(a), -.13 * math.cos(a), .085 + .018 * math.sin(a * 2)) for a in np.linspace(0, TAU, 11)[:-1]] + [J['Hips'] + V(.0, -.13, .085), J['Hips'] + V(.05, -.17, -.03), J['Hips'] + V(.055, -.15, -.24)], .022, 'rope', 5)
# the oar
sh = pipe([(0, 0, -.42), (.008, 0, .1), (0, 0, .62)], [.026, .024, .024], 7, 6, 'wood'); pad = slab([(-.03, .55), (.03, .55), (.095, .74), (.110, 1.0), (.105, 1.20), (.055, 1.10), (.040, 1.24), (-.015, 1.13), (-.055, 1.22), (-.10, 1.05), (-.105, .92), (-.095, .74)], .045, .012, 'palewood', .008, True, 1); q = pad.p; dye(pad, WET, (np.abs(q[:, 2] - .84) < .035) * .9); dye(pad, 'coral', (np.abs(q[:, 2] - .76) < .030) * .9); dye(pad, 'wood', ss(1.02, 1.2, q[:, 2]) * .8); streaks(sh, 'palewood', 3, 2, 12, .4); oar = fuse([crisp(pad, 40), sh, at(ball((0, 0, 0), .036, 'wood', 7, 5), (0, 0, -.43)), at(weed((0, -.02, 1.0), .30, .07, WE, 'leaf2', 0, 3, (0, -.2, -1)), (0, 0, 0))]); oar = m.hold(oar, 'Right')
def hipw(s): z = ss(.02, .34, J['Hips'][2] + .06 - s.p[:, 2]) * .7; k = ss(-.06, .06, s.p[:, 0]); return m.share(s, {'Hips': 1 - z, 'LeftUpLeg': z * k, 'RightUpLeg': z * (1 - k)})
parts = [*bones, (sk, 'Head'), (jaw, 'jaw'), *teeth, *low, *eye_, (heart, 'Spine1'), (goldy, 'fish'), *[(s, hipw(s) if b == 'hips?' else b) for s, b in we], (star, 'Head'), *barn, (rope_, hipw(rope_)), (oar, 'RightHand')]
m.one(parts, reach=.10)
# ---- movements: he drags one leg, his head hangs over, the jaw clacks
def life(k=1.0, jaw=8, arm=0, reach_=0):
    def f(u, p, s):
        p.rot('fish', 0, 360 * u, 0); p.move('fish', 0, 0, .05 * S_(u * 2)); p.rot('jaw', jaw + 5 * S_(u * 2, .1) * k); p.rot('Head', 0, 0, -10 + 4 * S_(u, .2))
        if arm: carry(p, m, 'Right', 'ready', 0, arm)
        if reach_: o = place(p, 'Spine2'); reach(p, 'Left', o + V(.20 + .03 * S_(u), -.52 + .03 * S_(u, .3), .02 + .05 * S_(u, .1)), unit(V(-.1, -1, .15)), (-.1, 0, -1), (.7, .3, -.6))
    return f
m.nature = dict(crouch=.045, wide=.03, lean={'Spine': 4, 'Spine1': 15, 'Spine2': 15, 'Neck': 2, 'Head': (-24, 0, 0)}, out=6, also=life())
m.lend('idle', 'ready', also=lambda u, p, s: (life(1, 9 + 9 * bump(u, .55, .60, .66) + 9 * bump(u, .66, .71, .78))(u, p, s), p.rot('Spine1', 2 * S_(u * 2), 5 * S_(u), 5 * S_(u, .1)), p.rot('Head', 5 * S_(u, .3), 12 * S_(u, .05), 9 * S_(u, .15)), p.rot('LeftForeArm', 0, 0, 8 * S_(u * 2, .2)), p.rot('LeftHand', 9 * S_(u * 3)))); m.lend('walk', 'walk', slow=1.35, lean={'Spine': (4, 0, 7), 'Spine1': 15, 'Spine2': (15, 8, -5), 'Neck': 2, 'Head': -24}, also=lambda u, p, s: (life(1, 10, .7, 1)(u, p, s), p.rot('Hips', 0, 0, 7 * S_(u, .1)), p.rot('RightLeg', 14)))
m.lend('run', 'run', slow=1.05, lean={'Spine': (6, 0, 5), 'Spine1': 20, 'Spine2': 16, 'Neck': -4, 'Head': -30}, also=life(1.6, 16, .5, 1))
def clack(at_, n=1): return lambda u, p, s: (life(0, 4 + 26 * bump(u, at_ * .4, at_, at_ + .1) + 14 * bump(u, at_ + .12, at_ + .2, at_ + .32))(u, p, s))
strike(m, 'attack', 'heavy', .62, .46, 1.25, also=clack(.42)); strike(m, 'attack2', 'cut', .30, .45, 1.05, also=clack(.4))
def grab(u, p, s):
    g = key(u, (0, 0), (.4, 1), (.52, 1), (.62, .2), (1, 0)); life(0, 8 + 30 * max(g, 0))(u, p, s); p.rot('Spine1', -16 * g); p.rot('Spine2', -12 * g); p.rot('Head', -18 * g); a = ss(0, .25, u) * ss(1, .8, u); o = place(p, 'Spine2'); l = bump(u, .5, .6, .95); reach(p, 'Left', o + V(.30 - .15 * l, -.22 - .36 * l, -.30 + .62 * max(g, 0) * (1 - l) + .30 * l), unit(V(.1, -.4 - l, 1 - .8 * l)), unit(V(0, -1, -.4 * l)), (.8, .4, -.5))
m.lend('cast', 'ready', slow=.4, cut=(0, 3.1), loop=False, also=grab)
m.lend('hit', 'flinch', also=clack(.2)); 
def flat(u, p, s): life(0, 8 + 22 * ss(.3, .7, u))(u * .5, p, s)
m.lend('death', 'fall_back', also=flat)
# rise: he lies as he fell, the light swells, he sits up with a jerk and stands
def up_(u, p, s): e = ss(.7, 1, u); life(0, 30 - 21 * e + 16 * bump(u, .1, .2, .3))((.5 + .5 * u) % 1.0, p, s); j = 5 * S_(s * 7) * bump(u, .05, .2, .42); p.rot('Spine2', j); p.rot('Head', -j * 1.5, 0, 12 * bump(u, .2, .45, .7)); p.rot('LeftHand', 20 * j / 5, 0, 0)
m.lend('rise', 'getup', slow=1.18, also=up_)
at45(m, 'attack', .46); at45(m, 'cast', .55); whole(m); m.save(OUT)
