"""nyxaroth, the Evernight Dragon: the largest of all, long and slender as the night; a crescent moon for horns with a star between them, a comet's mane down the neck, the galaxy in the wings, shards of starlight along the back."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dragon import *
OUT = args()[0]; g = rng(21)
b = Dragon(h=7.0, long=6.1, wide=1.02, neck=(4.3, 3.7), head=2.45, tail=(10.6, 8), leg=.60, thick=.96, rump=.95, knee=1.08, ear=.5, span=1.12, nf=5, bend_=.8); J, H, d, h = b.J, b.J['head'], b.hd, b.h; Hv = lambda x, y, z: H + V(x, y, z) * d
b.bone('moon', 'head', Hv(0, .16, .98), None)
# moon silver with a warm belly and the night only in her wings: violet on the violet of the Evernight could not be seen (looked at in the game)
SK, TOP, LOW, BEL, CY, VI, SIL = '#c6d2ff', '#8a98ff', '#9a86f4', '#ffc4e4', '#5fe6ff', '#c07bff', '#fff6d8'; NEB = ('#a9b8ff', '#e4eaff', '#ff9ae2', '#7fe6ff')
body = b.trunk(6600, SK, vox=.0165, chest=1.08, belly=.94, rump=.98, legs=1.18, muscle=1.2, tail=.105, neck=(.158, .118, .092, .078, .072)); low = b.plates(body, BEL, n=30); p, n = body.p, body.normals()
dye(body, TOP, ss(.2, .95, n[:, 2]) * .8); nebula(body, 5, .42, NEB, (1 - low) * .85, .62, .60); dye(body, LOW, ss(2.2, .6, p[:, 2]) * .6 * (1 - low)); W = b.weights(body); L = [(body, W)]; add = lambda s, w: L.append((s, w))
st = stars_on(body, 80, .15, '#fff8e0', .06, lambda P_, N_: (1 - low) * ss(-.2, .3, N_[:, 2] + .3) * ss(1.5, 2.6, P_[:, 2]), 4, vary=.6); add(st, W[:, st.root])
# constellations on neck and flank: stars joined by threads
for x in (1, -1):
    for i, P in enumerate(([J['neck3'] + V(.7 * x, .2, .1), J['neck2'] + V(.8 * x, -.1, .3), J['neck2'] + V(.9 * x, .7, -.3), J['neck1'] + V(1.1 * x, .1, .1)], [J['chest'] + V(1.3 * x, -.2, -.6), J['chest'] + V(1.3 * x, 1.0, .1), J['spine'] + V(1.3 * x, .1, -.5), J['spine'] + V(1.3 * x, 1.2, .1), J['hips'] + V(1.3 * x, .1, -.5)])): v = vein(body, P, .060, '#8fdcff', .30, 7, .10, i, .03, (1, 1)); add(v, W[:, v.root])
    # the breast: light comes through
# the head: long and fine, the cheeks drawn back into shards
vx = .028 * d; f = Field(Hv(-.75, -1.6, -.7), Hv(.75, .65, .8), vx); f.ell(Hv(0, .0, .06), np.array([.28, .38, .26]) * d); f.chain([Hv(0, -.18, .08), Hv(0, -.62, .04), Hv(0, -1.12, -.04), Hv(0, -1.32, -.07)], [.235 * d, .165 * d, .125 * d, .105 * d], .07 * d); f.limb(Hv(0, -1.28, .02), Hv(0, -.30, .27), .035 * d, .055 * d, .06 * d)
for x in (1, -1): f.limb(Hv(.10 * x, -.72, .15), Hv(.33 * x, -.02, .30), .045 * d, .075 * d, .04 * d); f.ell(Hv(.22 * x, -.06, -.05), np.array([.13, .24, .15]) * d, .07 * d); f.ell(Hv(.20 * x, -.40, .095), np.array([.075, .165, .065]) * d, .02 * d, cut=True); f.ell(Hv(.075 * x, -1.33, -.01), np.array([.040, .055, .038]) * d, .04 * d); f.ell(Hv(.088 * x, -1.385, -.01), np.array([.020, .034, .020]) * d, .01 * d, cut=True); f.limb(Hv(.13 * x, -1.10, -.13), Hv(.21 * x, -.28, -.15), .040 * d, .055 * d, .05 * d)
f.ell(Hv(0, -.72, -.25), np.array([.16, .66, .085]) * d, .03 * d, cut=True); skull = blob(f, 2100, SK); q = (skull.p - H) / d; nn = skull.normals(); dye(skull, TOP, ss(.2, .9, nn[:, 2]) * .8); nebula(skull, 9, 1.0, NEB, ss(-.05, .1, q[:, 2]) * .7, .65, .58); dye(skull, BEL, ss(-.06, -.16, q[:, 2]) * ss(-.1, -.3, q[:, 1]) * .8); glow(skull, CY, .40, ss(-.155, -.20, q[:, 2]) * ss(.16, .10, np.abs(q[:, 0])) * ss(-.25, -.4, q[:, 1]) * (nn[:, 2] < 0)); add(skull, 'head')
f = Field(Hv(-.6, -1.5, -.8), Hv(.6, .4, .2), vx); f.chain([Hv(0, -.06, -.20), Hv(0, -.50, -.32), Hv(0, -1.10, -.29), Hv(0, -1.24, -.29)], [.18 * d, .14 * d, .100 * d, .085 * d], .05 * d); [f.limb(Hv(.17 * x, -.06, -.15), Hv(.11 * x, -.60, -.28), .09 * d, .07 * d, .05 * d) for x in (1, -1)]; f.ell(Hv(0, -.72, -.14), np.array([.17, .72, .125]) * d, .03 * d, cut=True); jaw = blob(f, 900, SK); q = (jaw.p - H) / d; dye(jaw, BEL, ss(-.27, -.38, q[:, 2]) * .8); glow(jaw, CY, .40, ss(-.28, -.23, q[:, 2]) * ss(.14, .09, np.abs(q[:, 0])) * ss(-.15, -.3, q[:, 1])); add(jaw, 'jaw'); add(lock([Hv(0, -.30, -.21), Hv(0, -.76, -.205), Hv(.0, -1.12, -.20)], [.11 * d, .10 * d, .03 * d], [.04 * d, .03 * d, .015 * d], (0, 0, 1), '#d58cff', '#ffd0ff', 6), 'jaw')
def glint(P, r, l, col, tip, a, seed=0): s = gem(l, r, 6, col, .36, .66, seed=seed, a=a, foot=.06 * l); t = np.clip(s.p[:, 2] / l, 0, 1); dye(s, tip, ss(.25, 1, t) * .8); return s
for x in (1, -1):
    for y, l, w in ((-1.27, .17, .080), (-1.12, .10, .105), (-.98, .12, .125), (-.84, .08, .14), (-.70, .10, .155)): add(horn([Hv(x * w, y, -.12), Hv(x * w * 1.05, y - .01, -.12 - l * .6), Hv(x * w * .95, y - .04, -.12 - l)], .026 * d * (1 + l), 5, SIL, 3), 'head')
    for y, l, w in ((-1.18, .17, .075), (-1.04, .09, .095), (-.90, .10, .11), (-.76, .07, .125)): add(horn([Hv(x * w, y, -.25), Hv(x * w * 1.12, y - .02, -.25 + l * .6), Hv(x * w * 1.05, y - .03, -.25 + l)], .024 * d * (1 + l), 5, SIL, 3), 'jaw')
    # eyes without a pupil: two long stars
    e = ball(Hv(.190 * x, -.40, .092), np.array([.050, .125, .050]) * d, CY, 12, 8); e.a[:] = .30; dye(e, '#e8ffff', ss(.10, .03, np.abs((e.p[:, 1] - Hv(0, -.40, 0)[1]) / d)) * .8); add(e, 'head'); s4 = star(.115 * d, '#ffffff', .05, 4, .22, .35); add(at(s4, Hv(.225 * x, -.415, .097), R(0, 0, 90 * x) @ R(90, 0, 0) if False else np.stack([V(0, 1, 0), V(0, 0, 1), V(1, 0, 0)], 1) if x > 0 else np.stack([V(0, -1, 0), V(0, 0, 1), V(-1, 0, 0)], 1), V(1.9, .85, 1)), 'head')
    # the crescent: each horn half a moon, standing on the brow
    A = np.radians(np.linspace(-78, 62, 7)); mc, mr = Hv(0, .16, .92), .66 * d; P = [Hv(.13 * x, .06, .20)] + [mc + V(x * math.cos(a) * mr, .12 * d * math.sin(a) ** 2, math.sin(a) * mr) for a in A]; c = horn(P, .120 * d, 9, SIL, 20, tip=.0, flat=.62, up=(0, 1, 0), power=.72); t = np.clip((c.p[:, 2] - Hv(0, 0, .2)[2]) / (1.35 * d), 0, 1); dye(c, '#8d86e8', ss(.22, .0, t) * .9); dye(c, '#fff6d8', ss(.4, 1, t) * .7); c.a = 1 - .55 * ss(.15, .9, t); add(c, 'head')
    c = horn([Hv(.24 * x, .16, .16), Hv(.38 * x, .52, .28), Hv(.42 * x, .98, .24), Hv(.36 * x, 1.42, .42)], .075 * d, 7, '#7a6cf0', 9, tip=.0); t = np.clip((c.p[:, 1] - Hv(0, .16, 0)[1]) / (1.26 * d), 0, 1); glow(c, CY, .30, ss(.55, 1, t)); add(c, 'head')
    for i, (y, z, l, r_) in enumerate(((.06, -.02, .50, .060), (-.02, -.15, .40, .052), (-.14, -.24, .30, .044))): s = glint(None, r_ * d, l * d, '#7d6bff', CY, .42, i); add(at(s, Hv(.24 * x, y, z), aim(V(.42 * x, 1, -.05 - .12 * i))), 'jaw' if i == 2 else 'head')
    w = wisp([Hv(.10 * x, -1.30, -.10), Hv(.30 * x, -1.38, -.14), Hv(.42 * x, -1.10, -.42), Hv(.62 * x, -.92, -.56), Hv(.66 * x, -.60, -.86)], .030 * d, VI, CY, .32, .8, 5, 11, foot=.9, start=.1); add(w, 'head')
ms = star(.235 * d, '#fff8dc', .04, 8, .30, .40); add(at(ms, J['moon'] if 'moon' in J else b.head['moon'], (90, 0, 0)), 'moon'); ms = star(.20 * d, '#bfefff', .10, 4, .24, .5); add(at(ms, b.head['moon'], (90, 0, 45)) if False else at(ms, b.head['moon'], R(0, 0, 90) @ R(90, 0, 0)), 'moon')
for i in range(3): a = TAU * i / 3; add(at(star(.055 * d, '#ffffff', .05, 4, .3, .4), b.head['moon'] + V(math.cos(a) * .34, 0, math.sin(a) * .34) * d, (90, 0, 0)), 'moon')
# the comet's mane, from the skull down the neck; shards of starlight on from the shoulders to the tail
BL_ = b.backline(46)
for i, (c, up_, al, bn, t) in enumerate(BL_):
    T_ = h * b.th; hgt = np.interp(t, [0, .10, .20, .30, .38, .48, .56, .78, 1], [.02, .062, .082, .115, .170, .170, .12, .050, .01]) * T_; z = b.onto(body, c, up_, al, .06)
    if t < .33 and t > .012:
        for k in range(2): sd = V((1 if k else -1) * g.uniform(.10, .34), 0, 0); l = (1.15 + .75 * math.sin(math.pi * min(1, t / .30))) * g.uniform(.8, 1.15); w = wisp([z + sd * .5 - up_ * .16, z + up_ * l * .42 + al * l * .28 + sd, z + up_ * l * .56 + al * l * .85 + sd * 1.8, z + up_ * l * .42 + al * l * 1.45 + sd * 2.2 + V(0, 0, .10 * math.sin(i * 1.7))], .27 * (.7 + .5 * math.sin(math.pi * min(1, t / .32))), '#5f48e0' if (i + k) % 3 else VI, CY if (i + k) % 2 else '#ffb8ff', .34, .55, 5, 7, foot=.9, start=.25); add(w, bn)
    elif t < .93 and i % 1 == 0:
        s = .30 + 1.0 * math.exp(-((t - .40) / .08) ** 2) + .35 * math.exp(-((t - .60) / .14) ** 2); s *= 1.18 if i % 2 else .74; m_ = glint(None, .135 * s * 1.1, 1.05 * s, '#5a48e8' if i % 3 else '#a55cf0', CY if i % 3 else '#ffc0ff', .42, i); add(at(m_, z - up_ * .16, aim(unit(up_ + al * .75))), bn)
        if s > .8 and i % 2: [add(at(glint(None, .09 * s, .62 * s, '#7d6bff', CY, .42, i + 50), z + V(x * .22 * s, .05, -.06), aim(unit(up_ * .8 + al * .6 + V(x * .55, 0, 0)))), bn) for x in (1, -1)]
# the tail ends in a sickle of light and a comet's train
e, dr = b.tailend(body); e = e - dr * .22; A = np.radians(np.linspace(-118, 118, 15)); o = np.array([(-math.cos(a) * .86 + .86, math.sin(a) * .98) for a in A] + [(-math.cos(a) * .60 + .98, math.sin(a) * .86) for a in A[::-1][1:-1]]); s = slab(o, .12, .04, SIL, .05, True, 0); s = at(s, e - dr * .10, np.stack([dr, np.cross(V(1, 0, 0), dr) * -1, V(1, 0, 0)], 1)); u = np.clip((s.p - e) @ dr / 1.4, 0, 1); dye(s, '#8d86e8', ss(.35, .0, u)); s.a = 1 - .55 * ss(.2, .9, u); add(s, 'tail8')
for i in range(9): a = TAU * i / 9; o = V(math.cos(a) * .16, 0, math.sin(a) * .16); l = g.uniform(1.3, 2.4); w = wisp([e - dr * .6 + o, e + dr * .4 + o * 2.4, e + dr * l * .7 + o * 3.0 + V(0, 0, .10), e + dr * l + o * 2.2 + V(0, 0, .25)], .115, '#5f48e0', (CY, VI, '#ffb8ff')[i % 3], .34, .6, 5, 6, foot=.9); add(w, 'tail8')
# the wings: the galaxy itself
def paint(s):
    u = s.u; nebula(s, 11 + s.pan, .34, ('#1f1a7a', '#4632b8', '#d650e0', '#30a6f4'), 1.0, .46, .55); dye(s, '#2a2090', ss(.72, 1, s.rib) * .55); dye(s, '#8fe8ff', ss(.90, 1, u) * .75)
    if s.pan == 0: dye(s, '#2f2796', 1.0)
    s.a = np.minimum(s.a, 1 - .55 * ss(.3, .95, u) * (1 - s.rib * .4))
tr = lambda i, v: .05 * math.sin(v * 9 + i * 2) ** 2
for k_, (s, w) in enumerate(b.membranes(nu=9, nv=6, scallop=.20, paint=paint, tear=tr)):
    add(s, w)
    if s.pan == 0 if hasattr(s, 'pan') else k_ >= 10: continue
    q = stars_on(s, 9 if k_ < 8 else 18, .24, '#fffbe8', .05, None, 40 + k_, vary=.7); add(q, w[:, q.root])
for s, w in b.ribs(TOP, .025, '#a48cff', 6, SIL): add(s, w)
for l in LEGS: k = b.paw(l, SK, 1.25, SIL, 380, 3); dye(k, LOW, ss(.5, .0, k.p[:, 2]) * .5); add(k, b.weigh(k.p, [l[0] + 'Ft' + l[1], l[0] + 'To' + l[1]], .08))
for l, x in (('fL', 1), ('fR', -1), ('hL', 1), ('hR', -1)):      # shards behind elbow and heel
    a = J[l[0] + 'Ft' + l[1]]; [add(at(glint(None, .11, .85 - .18 * i, '#6a58f0', CY, .42, i), a + V(.02 * x, .10, .30 + .42 * i), aim(V(.15 * x, 1, .75))), l[0] + ('Ft' if i == 0 else 'Lo') + l[1]) for i in range(2)]
b.marks['mouth'] = ('head', tuple(Hv(0, -1.32, -.20))); b.marks['star'] = ('moon', tuple(b.head['moon']))
b.one(L, reach=1.2, sun=.28, low=.34)
def moon(u, p, s, k=1): p.turn('moon', (0, 1, 0), 360 * u * k); p.move('moon', 0, 0, .05 * d * S(u * 2 if k else u))
def lanes(name='breath_lanes', secs=4.4, a=.27, c=.86):
    """from the air: two great beats while it draws in, then it sails and breathes down before it, from a to c"""
    def f(u, p):
        s = key(u, (0, 0), (a * .85, 0), (a + .04, 1), (c, 1), (c + .08, 0), (1, 0)); g_ = key(u, (0, 0), (a * .7, 1), (a, .2), (a + .05, 0), (1, 0)); q = 1 - s; b.air(p, 1); B = S(u / a * 2 if u < a else 0) * q if u < a else (S((u - c - .02) / (1 - c - .02)) * q if u > c else 0); p.move('hips', 0, 0, -.05 * h * B); p.rot('hips', -8 * g_ + 5 * s); p.rot('chest', -6 * g_ + 4 * s); b.necks(p, -26 * g_ + 8 * s, -22 * g_ + 10 * s, 8 * s, 16 * g_ + 14 * s + .7 * S(u * 40) * s, 7 * S(u * 3) * s); p.rot('jaw', 8 + 38 * s + 1.5 * S(u * 40) * s); b.tail_(p, u * 2, 6, -8 + 6 * s); t = max(0, B); b.w.pose(p, {'spread': 1 - .42 * t, 'tuck': .42 * t + 1e-6}, flap=6 + 34 * B + 8 * s + 3 * S(u * 3) * s); moon(u, p, 0, 2)
    b.clip(name, secs, f, False)
def darkness(name='darkness', secs=4.0, hit=.50):
    """draws the wings about itself till only the moon is seen, and flings the night out"""
    def f(u, p):
        g_ = key(u, (0, 0), (.24, 1), (hit - .07, 1.05), (hit, 0), (1, 0)); s = key(u, (0, 0), (hit - .05, 0), (hit + .03, 1), (.80, 1), (1, 0)); m = float(np.clip(g_ + s, 0, 1)); p.move('hips', 0, .06 * h * g_, -.16 * h * g_ - .02 * h * s); p.rot('hips', 3 * g_ - 7 * s); p.rot('chest', 5 * g_ - 9 * s); b.necks(p, -20 * g_ - 16 * s, -18 * g_ - 16 * s, 2 * g_ - 10 * s, 40 * g_ - 18 * s, 6 * S(u * 3) * s, 2 * S(u * 26) * s); p.rot('jaw', 40 * s); b.tail_(p, u * 2, 6, 14 * s - 6 * g_); b.w.pose(p, {'fold': 1 - m + 1e-6, 'veil': m * max(0, min(1, g_)), 'mantle': m * (1 - max(0, min(1, g_)))}, flap=10 * s + 2 * S(u * 9) * s, sweep=-10 * s); p.move('moon', 0, 0, .28 * d * s); p.turn('moon', (0, 1, 0), 720 * float(ss(0, 1, u))); b.feet(p)
    b.clip(name, secs, f, False)
if 'still' in args(): b.rest(also=moon)
else:
    b.rest(6.0, also=moon); b.stride('walk', 2.7, .62 * h, also=lambda u, p, s: moon(u, p, s, 1)); b.gallop('run', 1.25, also=lambda u, p, s: moon(u, p, s, 1)); b.maul('attack', 1.7, .44, also=moon); b.rake('attack2', 1.8, also=moon); b.roar('cast', 2.8, also=lambda u, p, s: moon(u, p, s, 2)); b.breathe('breath', 3.8, wide=28, also=moon); b.tailsweep('tail_sweep', 2.2, also=moon); b.gale('wing_gust', 3.0, high=22, also=moon); b.soar('fly', 2.1, also=moon); b.soar('glide', 4.0, 0, also=moon); lanes(); darkness(); b.wince('hit', .9, also=moon); b.die('death', 4.2, also=moon)
b.save(OUT)
