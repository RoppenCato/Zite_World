"""storm_harpy: she does not fly in the storm, she wears it. Four narrow wings like scythes that beat in turn, as a dragonfly's; hair of thundercloud with a crest of lightning in it; a coral throat that swells before the thunder; and in both claws, as on an old coin, the bolt. Her claws hang at the nought (the game lifts her)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from coast import *
OUT = args()[0]; SL, ST, SKY, WH, LIT, CY, GR = '#27397f', '#3563c4', '#55b4f0', '#f7fbff', '#ffe03a', '#8ffcff', '#aeb9e6'
HK = 1.30; HS = lambda x, y, z: V(0, -.03, 1.43) + V(x, y, z) * HK
r = Rig({'root': (None, (0, 0, 0)), 'body': ('root', (0, .06, .92), (0, .10, .76), .12), 'chest': ('body', (0, .03, 1.00), (0, -.02, 1.20), .13), 'neck': ('chest', (0, -.01, 1.27), (0, -.03, 1.40), .06), 'head': ('neck', (0, -.03, 1.43), (0, -.06, 1.62), .10), 'jaw': ('head', HS(0, -.07, .045), HS(0, -.19, .01), .02), 'pouch': ('chest', (0, -.09, 1.30), (0, -.14, 1.22), None), 'crest': ('head', HS(0, .03, .23), HS(0, .1, .47), .02), 'mane': ('head', HS(0, .13, .09), HS(0, .29, -.03), .08), 'bolt': ('root', (0, -.12, .06), None)})
r.rad['pouch'] = .05
UP = [V(.10, .06, 1.20), V(.44, .13, 1.52), V(.86, .24, 1.80), V(1.24, .42, 1.86), V(1.55, .66, 1.72)]; LO = [V(.10, .10, 1.06), V(.42, .24, 1.02), V(.78, .42, .88), V(1.08, .62, .66)]
for n, P in (('u', UP), ('l', LO)):
    for i in range(3): a, b = (np.array(spline(np.array(P), t)) for t in ((0, .30, .62)[i], (.30, .62, 1.0)[i])); r.pair('w%s%d' % (n, i), 'chest' if i == 0 else 'w%s%d' % (n, i - 1), a, b, .035)
r.pair('tl', 'body', V(.03, .17, .74), V(.16, .44, .46), .03); r.pair('tk', 'tl', V(.16, .44, .46), V(.40, .82, .26), .03)
r.pair('th', 'body', V(.075, .05, .78), V(.10, -.08, .54), .065); r.pair('sh', 'th', V(.10, -.08, .54), V(.10, .05, .28), .03); r.pair('ft', 'sh', V(.10, .05, .28), V(.10, -.04, .16), .03)
L = []; add = lambda s, w: L.append((s, r.share(s, w) if isinstance(w, dict) else w)); two = lambda f: [f(x, c) for x, c in ((1, 'L'), (-1, 'R'))]
# ---- body: a tern's, upright: slate behind, white before
f = Field(V(-.26, -.24, .44), V(.26, .30, 1.72), .0125); f.ell((0, -.025, 1.13), (.150, .135, .150)); f.ell((0, .055, .95), (.092, .088, .13), .08); f.ell((0, .08, .80), (.118, .118, .09), .07); f.chain([(0, .0, 1.24), (0, -.015, 1.34), (0, -.03, 1.44)], [.085, .056, .060], .05); [f.chain([(.066 * x, .06, .80), (.092 * x, -.01, .66), (.102 * x, -.075, .55)], [.080, .068, .036], .04) for x in (1, -1)]; [f.ell((.085 * x, .05, 1.18), (.06, .065, .07), .05) for x in (1, -1)]
b_ = blob(f, 1150, ST, 1); p, n = b_.p, b_.normals(); dye(b_, SL, ss(.0, .7, n[:, 1]) * .9); dye(b_, WH, ss(-.10, -.50, n[:, 1]) * ss(.60, .75, p[:, 2])); dye(b_, SKY, ss(.72, .58, p[:, 2]) * .8); dye(b_, GR, ss(-.1, -.5, n[:, 1]) * ss(.95, .72, p[:, 2]) * .6); W = r.smooth(b_, r.weigh(p, ['body', 'chest', 'neck', 'head', 'thL', 'thR'], .025), 3); add(b_, W)
# breast feathers in three rows, trousers of feathers
g = rng(3)
for z, n_, l, y0 in ((1.05, 7, .13, -.105), (.94, 6, .13, -.085), (.84, 5, .12, -.055)):
    for i, a in enumerate(np.linspace(-62, 62, n_)): x = math.sin(math.radians(a)); q = V(x * (.128 if z > 1 else .115), y0 * math.cos(math.radians(a)) + .035 * (1 - math.cos(math.radians(a))) + .0, z + .02); add(lock([q + V(0, .01, .05), q + V(x * .012, -.018 * math.cos(math.radians(a)), 0), q + V(x * .02, -.012, -l * .8)], [.030, .036, .004], [.012, .014, .002], (x, -1, .2), WH, GR if (i + int(z * 50)) % 2 else SKY, 2, sides=5), 'chest' if z > .95 else 'body')
def legs(x, c):
    for i, a in enumerate((0, 72, 144, 216, 288)): q = V(.100 * x + .042 * math.sin(math.radians(a)), -.055 + .042 * -math.cos(math.radians(a)), .60); d = (q - V(.10 * x, -.055, .60)); add(lock([q + V(0, .02, .06), q + d * .5 + V(0, -.02, -.02), q + d * .4 + V(0, .0, -.13)], [.034, .036, .003], [.018, .018, .002], d, SKY, WH, 2, sides=5), 'th' + c)
    K, F_ = V(.10 * x, -.08, .54), V(.10 * x, .05, .28); add(limb(K, F_, [(.032, 0), (.024, .2), (.021, .8), (.028, 1.0)], 7, SUN), 'sh' + c); add(fuse([ball(F_, .031, '#ffb21f', 7, 5), limb(F_, V(.10 * x, -.04, .17), [(.026, 0), (.024, .6), (.030, 1)], 7, SUN)]), 'ft' + c)
    for dx, l in ((-.055, .15), (0, .175), (.055, .15)): q = V(.10 * x, -.05, .165); t = q + V(dx * .9, -l * .62, .010); add(fuse([pipe([q, lerp(q, t, .55) + V(0, 0, .022), t], [.022, .022, .017], 6, 5, SUN), horn([t + V(0, .012, .004), t + V(0, -.038, .004), t + V(0, -.058, -.040), t + V(0, -.040, -.078)], .018, 6, SL, 4)]), 'ft' + c)
    q = V(.10 * x, -.02, .170); add(horn([q, q + V(0, .055, -.02), q + V(0, .075, -.07), q + V(0, .045, -.105)], .020, 6, SL, 5), 'ft' + c)
two(legs)
# ---- the wings: an arm, eleven feathers fanned behind it, a line of lightning through them
def wing(name, P, trail, n_, l0, l1, cols, seed):
    P = np.array(P); T = np.linspace(0, 1, 25); C_ = np.array([spline(P, t) for t in T]); tr = unit(np.asarray(trail, float)); g = rng(seed)
    def wt(s, x, c, t=None):
        t = T[((s.p[:, None] * [x, 1, 1] - C_[None]) ** 2).sum(2).argmin(1)] if t is None else np.full(len(s.p), t); a, b = ss(.24, .36, t), ss(.55, .69, t); return r.share(s, {'w%s0%s' % (name, c): 1 - a, 'w%s1%s' % (name, c): a * (1 - b), 'w%s2%s' % (name, c): b})
    out = []
    tan = lambda t: unit(np.array(spline(P, min(1, t + .03))) - np.array(spline(P, max(0, t - .03))))
    for i in range(n_):
        t = .05 + .93 * i / (n_ - 1); k = i / (n_ - 1); d = tan(t); c = unit(tr - d * (tr @ d)); w = lerp(c, d, float(ss(.25, 1.0, k)) * .86); w = unit(w); nm = unit(np.cross(d, c)); l = lerp(l0, l1, k ** 1.3) * g.uniform(.94, 1.06); q = np.array(spline(P, t)) + nm * (.006 * (-1) ** i); m = (.060 + .014 * (1 - k)) * (1.12 if name == 'l' else 1.0)
        s = lock([q, q + w * l * .35 + nm * .012, q + w * l * .72 + nm * .010, q + w * l - nm * .012], [m * .75, m * 1.15, m * 1.05, .008], [.009, .010, .007, .002], nm, cols[0], cols[1], 4, .25, 4); u = np.clip(((s.p - q) @ w) / l, 0, 1); dye(s, cols[2], ss(.62, .72, u)); dye(s, cols[3], ss(.88, .95, u)); out.append((s, t))
    for i in range(6): t = .06 + .80 * i / 5; d = tan(t); c = unit(tr - d * (tr @ d)); w = unit(lerp(c, d, .25 + .4 * t)); nm = unit(np.cross(d, c)); q = np.array(spline(P, t)); out += [(lock([q + nm * .016 * sg, q + w * l0 * .28 + nm * .024 * sg, q + w * l0 * .50 + nm * .012 * sg], [.050, .052, .006], [.008, .008, .002], nm, cols[4], cols[0], 2, .25, 4), t) for sg in (1, -1)]
    R_ = [.030, .036, .032, .024, .016, .004]; arm = pipe([np.array(spline(P, t)) for t in np.linspace(0, .97, 6)], R_, 7, 10, cols[4], ends=('round', 'tip')); dye(arm, cols[1], ss(.5, 1, arm.normals()[:, 2]) * .4)
    zz = []; [zz.append(np.array(spline(P, t)) + unit(tr - tan(t) * (tr @ tan(t))) * (.055 if i % 2 else .125) * (1.0 - .3 * t)) for i, t in enumerate(np.linspace(.10, .90, 9))]; z_ = [pipe([a, b], [.0135, .0135], 4, 1, LIT, ends=('round', 'round')) for a, b in zip(zz, zz[1:])]; [paint_(q, LIT) for q in z_]
    for q in z_: q.a[:] = .10
    for x, c in ((1, 'L'), (-1, 'R')):
        for s, t in out: s2 = s if x > 0 else mirror(s); add(s2, wt(s2, x, c, t))
        for s in [arm] + z_: s2 = s if x > 0 else mirror(s); add(s2, wt(s2, x, c))
wing('u', UP, (-.10, .55, -.85), 11, .30, .62, (ST, SKY, WH, '#ffffff', SL), 4); wing('l', LO, (-.12, .42, -.90), 8, .27, .48, ('#159fbe', '#5fe6da', WH, '#ffffff', '#1f6fae'), 8)
# ---- the tail of a swallow
def tail(x, c):
    q0 = V(.03 * x, .17, .76)
    for i, (dx, l, w) in enumerate(((.30, 1.0, .034), (.20, .72, .036), (.09, .50, .038))):
        P = [q0, q0 + V(dx * .30 * x, .24 * l, -.22 * l), q0 + V(dx * .75 * x, .54 * l, -.42 * l), q0 + V(dx * 1.45 * x, .86 * l, -.50 * l)]; s = lock(P, [w * .8, w * 1.2, w * .75, .004], [.010, .010, .007, .002], (0, .5, 1), (SL, ST, SKY)[i], WH, 8, .25, 5); d = np.linalg.norm(s.p - q0, axis=1); t = ss(.36, .60, d); dye(s, LIT, ss(.80, .90, d / (1.13 * l)) * (i == 0)); add(s, {'tl' + c: 1 - t, 'tk' + c: t})
two(tail)
# ---- the head: a white face, a mask of night over the eyes, a small hooked beak; hair of cloud
H = V(0, -.03, 1.43); f = Field(H + V(-.16, -.20, -.07), H + V(.16, .16, .28), .0085); f.ell(H + V(0, .0, .125), (.092, .100, .105)); f.ell(H + V(0, -.038, .060), (.066, .070, .058), .03); [f.ell(H + V(.042 * x, -.062, .068), (.032, .030, .030), .02) for x in (1, -1)]; [f.ell(H + V(.040 * x, -.098, .118), (.030, .020, .026), .014, cut=True) for x in (1, -1)]
he = blob(f, 520, WH, 1); q = he.p - H; bd = ss(.026, .012, np.abs(q[:, 2] - .122 - .30 * np.abs(q[:, 0]) + .02)) * ss(.02, -.02, q[:, 1]); dye(he, SL, bd); dye(he, '#ffb0a8', np.exp(-((np.abs(q[:, 0]) - .048) ** 2 + (q[:, 2] - .058) ** 2 + (q[:, 1] + .085) ** 2) / .0006) * .8); add(lit(he, .10), 'head')
two(lambda x, c: (add(eye(H + V(.041 * x, -.088, .117), .031, (.12 * x, -1, -.03), '#ffb300', '#ffffff', .40, 1, .7, None, 0, True, .80), 'head'), add(lock([H + V(.010 * x, -.112, .124), H + V(.040 * x, -.122, .146), H + V(.075 * x, -.092, .166), H + V(.115 * x, -.045, .200)], [.008, .014, .012, .002], [.008, .011, .009, .002], (0, -.6, 1), SL, ST, 6, sides=5), 'head')))
bk = horn([H + V(0, -.080, .078), H + V(0, -.135, .078), H + V(0, -.175, .060), H + V(0, -.180, .022)], .031, 8, SUN, 7, flat=.85); dye(bk, '#ff8a1e', ss(.05, .03, bk.p[:, 2] - H[2])); add(bk, 'head'); add(horn([H + V(0, -.075, .048), H + V(0, -.120, .040), H + V(0, -.152, .036)], .022, 7, '#ff9a2a', 4, flat=.6), 'jaw')
g = rng(9); pf = []
for (x, y, z, k, b) in ((0, .02, .235, .070, 0), (.065, -.005, .205, .058, 0), (-.065, -.005, .205, .058, 0), (.098, .025, .150, .056, 0), (-.098, .025, .150, .056, 0), (0, .085, .195, .078, 0), (.075, .080, .130, .070, 0), (-.075, .080, .130, .070, 0), (.115, .055, .080, .048, 0), (-.115, .055, .080, .048, 0), (0, .150, .150, .080, 1), (.085, .155, .075, .070, 1), (-.085, .155, .075, .070, 1), (0, .215, .080, .078, 1), (.055, .225, .005, .062, 1), (-.055, .225, .005, .062, 1), (0, .270, .000, .060, 1), (0, .300, -.065, .042, 1), (.12, .03, .025, .034, 0), (-.12, .03, .025, .034, 0)):
    s = ball(H + V(x, y, z), np.array([1, 1, .86]) * k, GR, 7, 5, .07, int(g.randint(99))); m_ = s.normals()[:, 2]; dye(s, WH, ss(-.1, .5, m_)); dye(s, '#6f7fd0', ss(-.2, -.9, m_) * .8); add(s, 'mane' if b else 'head')
def zig(P, w, a=.08, k=1.0): return glow(fuse([lock([u_, lerp(u_, v_, .5), v_], [w * (1 - .8 * i / len(P[1:])), w * (1 - .8 * (i + .5) / len(P[1:])), w * (1 - .8 * (i + 1) / len(P[1:])) + .002], [w * .5] * 2 + [w * .3], (0, -1, 0), LIT, '#fff9c8', 2, .2, 4) for i, (u_, v_) in enumerate(zip(P, P[1:]))]), None, a)
for x, l, l2 in ((0, 1.25, 0), (.45, 1.0, 1), (-.45, 1.0, 1)): q = H + V(x * .10, -.02, .265 - .05 * l2); d = unit(V(x, .10, 1)); s_ = unit(np.cross(d, V(0, 1, 0))) * (1 if x >= 0 else -1); add(zig([q, q + (d * .075 + s_ * .032) * l, q + (d * .085 - s_ * .024) * l, q + (d * .175 + s_ * .020) * l, q + (d * .180 - s_ * .020) * l, q + d * .290 * l], .030 * (.8 + .2 * l)), 'crest')
for x, y, z in ((.10, .20, .02), (-.09, .22, .05), (0, .32, -.02)): q = H + V(x, y, z); add(zig([q, q + V(x * .3 + .015, .02, -.05), q + V(x * .3 - .015, .025, -.055), q + V(x * .5, .05, -.13)], .016), 'mane')
# the ruff and the throat
for i, a in enumerate(np.radians(np.arange(-150, 151, 37.5))): s = ball((math.sin(a) * .105, -math.cos(a) * .088 + .012, 1.265 + .030 * (1 - math.cos(a))), (.052, .050, .040), WH, 7, 5, .06, i); dye(s, '#8f9fe0', ss(.0, -.8, s.normals()[:, 2]) * .8); add(s, 'chest')
po = ball((0, -.112, 1.265), (.072, .062, .080), CORAL, 11, 8); dye(po, '#ff9a7a', ss(.2, -.7, po.normals()[:, 1]) * ss(-.3, .5, po.normals()[:, 2]) * .7); dye(po, '#c4283f', ss(.0, -.8, po.normals()[:, 2]) * .6); add(po, 'pouch')
# ---- the bolt
def bolt(l=1.15):
    P = [V(-l * .5, 0, 0), V(-l * .20, 0, .085), V(-l * .24, 0, -.005), V(l * .05, 0, .045), V(l * .24, 0, .005), V(l * .20, 0, -.085), V(l * .5, 0, 0)]; o = [lock([a, lerp(a, b, .5), b], w, [.026, .030, .026], (0, -1, 0), LIT, None, 2, .1, 6) for a, b, w in ((P[0], P[1], [.004, .034, .056]), (P[1], P[2], [.050, .046, .046]), (P[2], P[4], [.050, .040, .050]), (P[4], P[5], [.046, .046, .050]), (P[5], P[6], [.056, .034, .004]))]; s = fuse(o); dye(s, '#ffffff', ss(.6, 1, np.abs(s.normals()[:, 1])) * .5); s.a[:] = .10; return s
add(at(bolt(), (0, -.12, .06)), 'bolt'); add(at(star(.10, '#e8ffff', .04, 4, .22, .3), (-.575, -.12, .06), (90, 0, 0)), 'bolt'); add(at(star(.10, '#e8ffff', .04, 4, .22, .3), (.575, -.12, .06), (90, 0, 0)), 'bolt')
r.marks['tip'] = ('bolt', (0, -.16, .06)); r.marks['mouth'] = ('head', tuple(HS(0, -.19, .04)))
for s, w in L:
    if isinstance(w, str) and w in ('head', 'jaw', 'crest', 'mane'): s.p = H + (s.p - H) * HK; s.n = None
r.one(L, reach=.10, sun=.34, low=.34, ground=None)
# ---------------------------------------------------------------- movements
G0 = dict(at=(0, 0, 0), lean=(8, 0, 0), beat=1, um=6, lm=0, us=0, ls=0, fold=0, hd=(-4, 0, 0), jaw=0, pouch=0, tail=0, spread=0, legs=(0, 0, 0), bolt=(0, 0, 0), bt=(0, 0, 0), hold=1, crest=0)
def poise(p, d, u, s, n, rate=2.6, amp=1.0):
    v = lambda q: float(d[q]); ph = (u * n if n else s * rate); w = lambda q, a=0: S(ph * q, a); sl = (lambda q, a=0: S(u * q, a)) if n else (lambda q, a=0: S(s * .45 * q, a)); A = v('beat') * amp; b = d['lean']
    at_ = np.asarray(d['at'], float); p.move('root', *at_); p.move('body', 0, 0, -.035 * A * w(1, -.22)); p.rot('body', b[0] * .6, b[1] * .6, b[2]); p.rot('chest', b[0] * .4 + 2 * A * w(1, .1), b[1] * .4); h = d['hd']; p.rot('neck', h[0] * .4, h[1] * .4, h[2] * .4); p.rot('head', h[0] * .6 - 2 * A * w(1, .05), h[1] * .6, h[2] * .6); p.rot('jaw', 24 * v('jaw')); p.move('pouch', 0, -.075 * v('pouch') + .004 * w(1), -.035 * v('pouch')); p.rot('crest', 5 * w(1, .2) + v('crest'), 0, 5 * sl(2, .1)); p.rot('mane', 6 * w(1, -.15) , 4 * sl(1, .2))
    fo = v('fold')
    for c in 'LR':
        for q, a, m_, sw in (('u', 0.0, v('um'), v('us')), ('l', .5, v('lm'), v('ls'))):
            K_ = (1.0, .62, .72) if q == 'u' else (.9, .55, .6); lag = (0, -.10, -.20); f_ = (30, 34, 26) if q == 'u' else (26, 30, 24)
            for i in range(3): p.lift('w%s%d%s' % (q, i, c), f_[i] * K_[i] * A * w(1, a + lag[i]) + (m_ if i == 0 else m_ * .25) - fo * (38, 30, 20)[i]); p.swing('w%s%d%s' % (q, i, c), sw * (1, .5, .3)[i] - fo * (34, 40, 30)[i] - 5 * A * w(1, a + .25 + lag[i]))
        p.rot('tl' + c, 5 * w(1, -.2) + v('tail')); p.swing('tl' + c, -v('spread') + 3 * sl(1, .1)); p.rot('tk' + c, 9 * w(1, -.38) + v('tail') * .8); p.swing('tk' + c, -v('spread') * .6)
    bo = np.asarray(d['bolt'], float) + at_; t = d['bt']; M = rz(float(t[1])) @ rx(float(t[0])) @ ry(-float(t[2])); p.t['bolt'] = V(*(bo - at_)) + V(0, 0, -.018 * A * w(1, -.3)); p.R['bolt'] = M; ho = v('hold'); lg = np.asarray(d['legs'], float); G, P = fk(p)
    for x, c in ((1, 'L'), (-1, 'R')):
        g_ = P['bolt'] + M @ V(.10 * x, 0, 0) + M @ V(0, .11, .17); fr = P['body'] + G['body'] @ (V(.10 * x, .05, .28) - r.head['body'] + lg); p.foot(('th' + c, 'sh' + c, 'ft' + c), g_ * ho + fr * (1 - ho), pitch=(t[0] * .6) * ho + (1 - ho) * 24, knee=(0, -1, .15))
do = acting(r, poise, G0)
r.clip('idle', 3.0, lambda u, p: poise(p, {**G0, 'at': (.05 * S(u), 0, .04 * S(u, .3)), 'lean': (8, 4 * S(u), 5 * S(u, .1)), 'hd': (-4 - 8 * bump(u, .55, .62, .72), 24 * bump(u, .12, .25, .42) - 20 * bump(u, .52, .66, .84), 10 * bump(u, .12, .25, .42)), 'bt': (0, 5 * S(u), 4 * S(u, .3)), 'pouch': .15 + .15 * S(u, .1)}, u, 0, 7))
FLY = dict(lean=(34, 0, 0), hd=(-28, 0, 0), um=2, lm=-4, us=-8, ls=-10, tail=14, bolt=(0, .22, .06))
r.clip('walk', 1.5, lambda u, p: poise(p, {**G0, 'lean': (20 + 2 * S(u), 0, 4 * S(u)), 'hd': (-15, 0, 0), 'us': -4, 'ls': -5, 'tail': 7, 'bolt': (0, .10, .03), 'bt': (0, 0, 3 * S(u, .2))}, u, 0, 4))
r.clip('run', 1.0, lambda u, p: poise(p, {**G0, **FLY, 'lean': (46, 0, 6 * S(u)), 'hd': (-38, 0, 0), 'us': -16, 'ls': -18, 'tail': 20, 'bolt': (0, .34, .14), 'bt': (0, 0, 4 * S(u, .2))}, u, 0, 3, amp=1.05)); r.clips['fly'] = r.clips['run']
r.clip('glide', 2.0, lambda u, p: poise(p, {**G0, **FLY, 'lean': (52, 0, 8 * S(u)), 'hd': (-44, 0, 0), 'beat': .10, 'um': -24 + 3 * S(u), 'lm': 6 + 3 * S(u, .3), 'us': -20, 'ls': -18, 'bolt': (0, .36, .16)}, u, 0, 1))
# she strikes with the bolt held in both claws
do('attack', 1.1, [(0, G0), (.26, dict(at=(0, .16, .16), lean=(26, 0, 0), hd=(-20, 0, 0), bolt=(0, .26, .10), bt=(-20, 0, 0), um=18, lm=12, pouch=.5)), (.45, dict(at=(0, -.30, -.02), lean=(-30, 0, 0), hd=(20, 0, 0), bolt=(0, -.66, .52), bt=(-50, 0, 0), um=-14, lm=-10, us=22, ls=14, jaw=1, pouch=0, tail=-20)), (.58, dict(at=(0, -.24, .02), bolt=(0, -.60, .46))), (1, G0)])
# all four wings brought together before her: a clap
do('attack2', 1.3, [(0, G0), (.28, dict(at=(0, .10, .20), lean=(-14, 0, 0), beat=.1, um=26, lm=14, us=-34, ls=-34, pouch=.9, crest=-12, spread=14, hd=(-6, 0, 0))), (.36, dict(um=30, us=-38, ls=-38)), (.45, dict(at=(0, -.12, .10), lean=(18, 0, 0), beat=.05, um=-12, lm=22, us=62, ls=56, jaw=1, pouch=0, crest=14, hd=(-14, 0, 0), bolt=(0, .12, .04))), (.55, dict(us=58, ls=50, um=-14)), (.78, dict(beat=.9, um=6, lm=0, us=0, ls=0, jaw=0, at=(0, 0, 0))), (1, G0)])
# the bolt leaves her claws, climbs over her, turns there, and at .6 falls where the mark is
do('cast', 2.2, [(0, G0), (.12, dict(lean=(14, 0, 0), at=(0, 0, -.06), hold=1, pouch=.3)), (.22, dict(lean=(-4, 0, 0), at=(0, 0, .06), hold=0, legs=(0, .06, .05), bolt=(0, -.42, .70), bt=(0, 40, 0), hd=(-14, 0, 0))), (.36, dict(lean=(-16, 0, 0), at=(0, .02, .16), beat=.35, um=22, lm=-12, us=-6, ls=-4, spread=20, hd=(-24, 0, 0), bolt=(0, -.06, 2.10), bt=(0, 380, 0), pouch=1, crest=-6)), (.52, dict(beat=.12, um=26, lm=-14, bolt=(0, -.05, 2.18), bt=(0, 900, 0), at=(0, .02, .20))), (.60, dict(lean=(22, 0, 0), at=(0, -.10, .02), um=-10, lm=6, us=34, ls=20, beat=.1, hd=(-16, 0, 0), jaw=1, pouch=-.2, crest=16, spread=0, bolt=(0, -1.55, .55), bt=(70, 990, 80))), (.64, dict(bolt=(0, -1.75, -.80), bt=(80, 990, 90))), (.66, dict(bolt=(0, -1.75, -.90))), (.72, dict(beat=.8, bolt=(0, -.3, -.8), bt=(0, 990, 0), jaw=.4)), (.84, dict(lean=(4, 0, 0), um=6, lm=0, us=0, ls=0, jaw=0, bolt=(0, -.10, .0), bt=(0, 1080, 0), hold=.6, legs=(0, 0, 0))), (1, {**G0, 'bt': (0, 1080, 0)})]); r.clips['storm_mark'] = r.clips['cast']
do('hit', .53, [(0, G0), (.25, dict(at=(.04, .16, .02), lean=(-22, 14, 12), um=26, lm=20, us=16, ls=12, hd=(-14, -20, 12), jaw=1, bolt=(.06, -.14, .10), bt=(0, -12, 20), pouch=.4)), (1, G0)])
# the storm goes out of her: she drops, lands on her back upon her wings, and the bolt stands in the ground beside her and hums
do('death', 2.0, [(0, G0), (.16, dict(at=(0, .10, .22), lean=(-26, 0, 8), beat=.5, um=34, lm=24, jaw=1, hd=(-24, 0, 10), hold=.2, bolt=(-.40, -.30, .50), bt=(20, 0, 40))), (.36, dict(at=(0, .20, -.05), lean=(26, 14, 8), beat=.12, um=34, lm=30, us=10, ls=6, hold=0, legs=(0, .06, .06), bolt=(-.66, -.40, .74), bt=(0, 20, 84), hd=(-10, 0, 0))), (.52, dict(at=(0, .10, -.72), lean=(84, 0, 6), beat=0, um=-10, lm=4, us=8, ls=8, hd=(-34, 10, 0), jaw=.6, bolt=(-.70, -.42, 1.02), bt=(0, 22, 88), tail=-10, crest=-10, legs=(0, .44, .14))), (.58, dict(at=(0, .06, -.64), um=8, us=-6, ls=-2, legs=(0, .46, .18))), (.68, dict(at=(0, .04, -.72), um=-16, lm=2, us=11, ls=12, hd=(-30, 26, 10), legs=(0, .44, .10), bt=(0, 22, 92))), (.72, dict(bt=(0, 22, 85))), (.80, dict(bt=(0, 22, 89), jaw=.3)), (1, dict(bt=(0, 22, 88), hd=(-30, 32, 12)))])
r.ground('death', 'root', -.05, lambda u: u > .44, both=False)
r.save(OUT)
