"""shadow_beast, and rare_palehound with the word pale: a hulk of smoke before, low behind, a long jaw, a mane of black flames."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from night import *; from four import *
OUT = args()[0]; PALE = 'pale' in args()
if PALE: b = Four(h=1.46, long=1.42, wide=.23, neck=(.50, .30), head=.66, tail=(1.5, 5), leg=.66, rump=.90, knee=1.25, thick=.84, ear=.30)
else: b = Four(h=1.40, long=1.26, wide=.31, neck=(.46, .10), head=.70, tail=(1.2, 5), leg=.56, rump=.80, knee=1.1, thick=1.12, ear=.20)
J, H, d, h = b.J, b.J['head'], b.hd, b.h; g = rng(3)
if PALE: BASE, TOP, LOW, TIP, HOT, EYE, BONE = '#c3cdfb', '#f3f5ff', '#8088dc', '#8ff4ff', '#c8fbff', '#4fe0ff', '#fff3d6'
# Evernight is violet and blue all over: he is told from it by a hide near black, a mane rimmed with the moon, and one colour that nothing else there has, in eyes, throat, rents and claws
else: BASE, TOP, LOW, TIP, HOT, EYE, BONE = '#1a1238', '#33256e', '#0d0920', '#e6ecff', '#b4ff24', '#b4ff24', '#f0ffd0'
CLAW, RENT, DIM = (BONE, '#5fe6ff', TIP) if PALE else ('#b4ff24', '#b4ff24', '#3f35a4')      # DIM: the tongues of smoke on his sides; only the line along the back is pale, or he is a hedgehog and no shadow
b.bone('smA', 'chest', J['chest'] + V(0, -.05, .26 * h), J['chest'] + V(0, .35, .55 * h), .1); b.bone('smB', 'spine', J['spine'] + V(0, .0, .2 * h), J['spine'] + V(0, .4, .4 * h), .1); b.bone('smN', 'neck2', J['neck2'] + V(0, .05, .14 * h), J['neck2'] + V(0, .40, .30 * h), .1)
SM = ('smA', 'smB', 'smN', 'jaw', 'earL', 'earR')
def more(f, b):
    f.ell(J['chest'] + V(0, -.08, .10 * h), np.array([.20, .26, .17]) * h * (1 if not PALE else .72), .10)      # the hump of the shoulders
    if PALE: [f.limb(J['spine'] + V(.24 * x, -.30 + .15 * i, .05), J['spine'] + V(.10 * x, -.25 + .15 * i, -.27), .030, .022, .03) for x in (1, -1) for i in range(5)]
body = b.flesh(2300, BASE, chest=1.22 if not PALE else 1.0, belly=.80 if not PALE else .66, rump=.80 if not PALE else .78, neck=1.12 if not PALE else .92, legs=1.12 if not PALE else .92, muscle=1.25 if not PALE else .85, more=more, vox=.024)
p, n = body.p, body.normals(); dye(body, TOP, ss(.1, .9, n[:, 2]) * ss(.5 * h, .95 * h, p[:, 2]) * .9); dye(body, LOW, ss(-.1, -.8, n[:, 2]) * .8); dye(body, LOW, ss(.38, .12, p[:, 2]) * .8); spots(body, TOP, 4, 3.4, .30, .08, .6)
W = b.smooth(body, b.weigh(body, but=SM + ('head',) + tuple('tail%d' % i for i in range(1, 6))), 3)
# the head: a long wedge of a skull and a jaw of its own; light burns between them
vx = .028 * d; Hv = lambda x, y, z: H + V(x, y, z) * d
f = Field(Hv(-.8, -1.4, -.7), Hv(.8, .6, .8), vx); f.ell(Hv(0, -.06, .06), np.array([.33, .42, .30]) * d); f.chain([Hv(0, -.25, .03), Hv(0, -.62, -.04), Hv(0, -1.02, -.07)], [.27 * d, .20 * d, .145 * d], .08 * d)
for x in (1, -1):
    f.limb(Hv(.10 * x, -.62, .10), Hv(.33 * x, -.10, .24), .075 * d, .085 * d, .05 * d); f.ell(Hv(.25 * x, -.16, -.08), np.array([.15, .22, .14]) * d, .08 * d); f.ell(Hv(.245 * x, -.44, .075), np.array([.095, .13, .075]) * d, .02 * d, cut=True); f.ell(Hv(.075 * x, -1.13, -.03), np.array([.04, .04, .035]) * d, .01 * d, cut=True)
f.box(Hv(0, -.62, -.42), V(.6, .62, .22) * d, None, .02 * d, .03 * d, cut=True) if False else None
f.ell(Hv(0, -.66, -.27), np.array([.30, .52, .10]) * d, .04 * d, cut=True); skull = blob(f, 1000, BASE); q = (skull.p - H) / d; nn = skull.normals(); dye(skull, TOP, ss(.2, .9, nn[:, 2]) * .85); dye(skull, LOW, ss(-.02, -.2, q[:, 2]) * .7); glow(skull, HOT, .25, ss(-.13, -.21, q[:, 2]) * ss(-.25, -.4, q[:, 1]))
f = Field(Hv(-.7, -1.3, -.8), Hv(.7, .4, .2), vx); f.chain([Hv(0, -.08, -.22), Hv(0, -.45, -.38), Hv(0, -.98, -.35)], [.20 * d, .155 * d, .105 * d], .06 * d)
for x in (1, -1): f.limb(Hv(.16 * x, -.10, -.18), Hv(.12 * x, -.55, -.34), .10 * d, .08 * d, .05 * d)
f.ell(Hv(0, -.62, -.17), np.array([.26, .60, .14]) * d, .03 * d, cut=True); jaw = blob(f, 560, BASE); q = (jaw.p - H) / d; dye(jaw, LOW, ss(-.36, -.46, q[:, 2]) * .7); glow(jaw, HOT, .25, ss(-.35, -.27, q[:, 2]) * ss(.16, .10, np.abs(q[:, 0])) * ss(-.15, -.3, q[:, 1]))
teeth = [horn([Hv(x * w, y, -.13), Hv(x * w * 1.04, y - .02, -.13 - l * .6), Hv(x * w * .98, y - .05, -.13 - l)], .036 * d * (1 + l), 5, BONE, 3) for x in (1, -1) for w, y, l in ((.105, -1.02, .30), (.135, -.84, .17), (.165, -.68, .20), (.19, -.52, .13))]
low = [horn([Hv(x * w, y, -.30), Hv(x * w * 1.05, y - .02, -.30 + l * .6), Hv(x * w, y - .03, -.30 + l)], .032 * d * (1 + l), 5, BONE, 3) for x in (1, -1) for w, y, l in ((.09, -.94, .24), (.125, -.74, .15), (.145, -.60, .13))]
for t in teeth + low: t.a[:] = .55
def flame_eye(c, r, look): 
    e = at(ball((0, 0, 0), (r * 1.45, r * .55, r * .72), EYE, 10, 7), c, aim(look) @ R(90, 0, 0)); e.a[:] = .08; k = at(ball((0, 0, 0), (r * .60, r * .34, r * .42), '#ffffff', 8, 5), np.asarray(c) + unit(look) * r * .34, aim(look) @ R(90, 0, 0)); k.a[:] = .0; return fuse([e, k])
eyes = [flame_eye(Hv(.215 * x, -.45, .085), .105 * d, (x * .8, -.75, .22)) for x in (1, -1)]; small = [flame_eye(Hv(.315 * x, -.17, .085), .058 * d, (x, -.35, .25)) for x in (1, -1)] if not PALE else []
parts = [(body, W), (skull, 'head'), (jaw, 'jaw'), *[(k, 'head') for k in teeth + eyes + small], *[(k, 'jaw') for k in low]]
def smoke(root, D, ln, r, bone, own, seed, curl=.25, col=None, start=.25, seg=5, tip=None):
    """a tongue rooted at `root`, blowing along D; its outer half goes with the smoke's own bone"""
    k = rng(seed); D = unit(D); side = unit(np.cross(D, (k.uniform(-.3, .3), .2, 1))); u = unit(np.cross(side, D)); u = u if u[2] > 0 else -u; P = [root - D * r * .6, root + D * ln * .33 + u * ln * curl * .20, root + D * ln * .68 + u * ln * curl * .10 + side * ln * .08 * k.uniform(-1, 1), root + D * ln + u * ln * curl * 1.05]
    s = wisp(P, r, col or BASE, tip or DIM, .28 if (tip or DIM) == TIP else .62, .62, 6, seg, u, start=start); t = ss(.12, .75, s.t) * (.75 if own != bone else 0); parts.append((s, b.share(s, {bone: 1 - t, own: t} if own != bone else {bone: 1})))
# horns: swept back from the brow
for x in (1, -1):
    c = horn([Hv(.23 * x, .00, .24), Hv(.40 * x, .22, .46), Hv(.46 * x, .60, .56), Hv(.38 * x, .98, .78)], .085 * d, 6, LOW if not PALE else '#8f8fe0', 9, ridges=0); t = np.linspace(0, 1, len(c.p)); q = (c.p[:, 1] - H[1]) / d; glow(c, TIP, .25, ss(.45, .95, q)); parts.append((c, 'head'))
    if not PALE: c = horn([Hv(.31 * x, -.02, .02), Hv(.55 * x, .14, .06), Hv(.66 * x, .42, .20)], .06 * d, 5, LOW, 6); glow(c, TIP, .25, ss(.45, .70, np.abs(c.p[:, 0] - H[0]) / d)); parts.append((c, 'head'))
if PALE:
    for x in (1, -1): e = leaf(.62 * d, .30 * d, BASE, .25, .5, 5, TIP, .34, 0, .04 * d); e = at(e, Hv(.26 * x, .06, .10), R(0, x * 50, x * 24) @ R(-160, 0, 0)); parts.append((e, 'earL' if x > 0 else 'earR'))
# the mane of flames: three rows down neck and withers, then thinner along the back
N = [H + V(0, .08, .20 * d), J['neck2'] + V(0, .02, .165 * h), J['neck1'] + V(0, .0, .20 * h), J['chest'] + V(0, -.20, .28 * h), J['chest'] + V(0, .06, .27 * h), J['spine'] + V(0, .02, .20 * h), J['spine'] + V(0, .26, .17 * h), J['hips'] + V(0, .02, .15 * h)]; k_ = 1.0 if not PALE else .72
for i, (c, l, r, bn, own) in enumerate(zip(N, (.50, .72, .92, 1.02, .82, .56, .42, .34), (.085, .11, .14, .155, .13, .10, .085, .07), ('head', 'neck2', 'neck1', 'chest', 'chest', 'spine', 'spine', 'hips'), ('smN', 'smN', 'smA', 'smA', 'smA', 'smB', 'smB', 'smB'))):
    bn_ = bn if bn != 'head' else 'head'; smoke(c, (0, 1, .62 - .07 * i), l * k_, r * k_, bn_, own if bn != 'head' else 'head', i, .30, TOP if i % 2 else BASE, start=.25 if PALE else .40, tip=TIP)
    if i < 6:
        for x in (1, -1): smoke(c + V(x * (.12 + .012 * i) * h * (.72 if PALE else 1), .03, -.075 * h), (x * .55, 1, .28), l * .80 * k_, r * .85 * k_, bn, own if bn != 'head' else 'head', 20 + i * 2 + x, .22)
    if 0 < i < 5:
        for x in (1, -1): smoke(c + V(x * (.165 + .012 * i) * h * (.72 if PALE else 1), -.02, -.21 * h), (x * .42, 1, -.05), l * .66 * k_, r * .8 * k_, bn, own, 50 + i * 2 + x, .15)
for x in (1, -1):      # beard of the jaw, elbows, heels
    smoke(Hv(.20 * x, -.02, -.26), (x * .3, 1, -.35), .36 * k_, .075, 'jaw', 'jaw', 70 + x); s = 'L' if x > 0 else 'R'
    smoke(J['fLo' + s] + V(0, .06, .06), (x * .2, 1, .25), .42 * k_, .085 * k_, 'fUp' + s, 'fUp' + s, 80 + x); smoke(J['hFt' + s] + V(0, .02, .02), (x * .15, 1, .35), .36 * k_, .07 * k_, 'hLo' + s, 'hLo' + s, 90 + x); smoke(J['fFt' + s] + V(0, .02, .06), (x * .2, 1, .30), .26 * k_, .055 * k_, 'fLo' + s, 'fLo' + s, 95 + x)
tf = fur_on(body, 62, .30, .125, lambda P_, N_: np.stack([N_[:, 0] * .3, np.full(len(P_), .9), np.full(len(P_), -.30)], 1), None, DIM, lambda P_, N_: ss(.36 * h, .50 * h, P_[:, 2]) * ss(-.35, -.05, P_[:, 1]) * (ss(.95, .5, N_[:, 2])) + .8 * ss(-.35, -.8, N_[:, 2]) * ss(.4 * h, .5 * h, P_[:, 2]), 5, .5, 2)
tf.a = np.where(np.arange(len(tf.p)) % 7 == 6, .45, 1.0); parts.append((tf, W[:, tf.root]))
# three rents in the hide on each side, light burns behind them
for x in (1, -1):
    for i, (y, z, t, l) in enumerate(((-.10, .02, 24, .20), (.06, .05, 20, .25), (.22, .02, 16, .19))):
        c = J['chest'] + V(0, y + .16, z - .20 * h); k = np.argmin(((body.p - c) * [.0, 1, 1]) @ [0, 1, 1] ** 2 if False else np.abs(body.p[:, 1] - c[1]) + np.abs(body.p[:, 2] - c[2]) + 9 * (body.p[:, 0] * x < .05)); e = star(l * (.8 if PALE else 1.3), RENT, .22, 2, .20, .05); parts.append((at(e, body.p[k] + body.n[k] * .012, aim(body.n[k], (0, 0, 1)) @ R(0, 0, 90 + t * x)), W[:, np.full(len(e.p), k)]))
# spikes of dark glass down the back
if not PALE:
    for i, (c, l, bn) in enumerate(((J['chest'] + V(.02, -.26, .25 * h), .34, 'chest'), (J['chest'] + V(-.02, -.02, .26 * h), .42, 'chest'), (J['spine'] + V(.02, -.02, .20 * h), .34, 'spine'), (J['spine'] + V(-.01, .22, .16 * h), .27, 'spine'), (J['hips'] + V(.01, -.02, .15 * h), .23, 'hips'))):
        s = gem(l, .058, 5, '#cfd8ff', .5, .8, (.05, .30), i, a=.34, foot=.08); parts.append((at(s, c), bn))
# the tail: a rope of smoke that splits in three
T = [J['tail%d' % i] for i in range(1, 6)] + [b.tip['tail5']]; core = wisp([T[0] - V(0, .06, 0), *T[1:]], .088 * h * (1 if not PALE else .8), BASE, TIP, .3, .9, 7, 10, foot=.95, body=.18); parts.append((core, b.weigh(core, ['hips'] + ['tail%d' % i for i in range(1, 6)])))
for i, (a, x, l) in enumerate(((2, .5, .62), (2, -.6, .55), (3, .25, .60), (4, -.35, .45))): bn = 'tail%d' % (a + 1); smoke(T[a], (x, .9, .35 - .2 * i), l * k_, .075 * k_, bn, 'tail5' if a < 4 else bn, 100 + i, .35, start=.25 if PALE else .45, tip=TIP)
for l in LEGS: k = b.paw(l, LOW, 1.45 if not PALE else 1.3, CLAW, 200); q = k.p; parts.append((k, b.weigh(k.p, [l[0] + 'Ft' + l[1], l[0] + 'To' + l[1]], .02)))
if PALE:      # the Rider's collar, its chain broken; a little bell that has lost its tongue
    c0 = lerp(J['neck1'], J['neck2'], .45); ax = unit(J['neck2'] - J['neck1']); ring = at(metal(turn([(.215, -.05), (.235, -.045), (.24, 0), (.235, .045), (.215, .05)], 14, 'gold', (.92, 1)), 'gold'), c0, aim(ax)); parts.append((ring, 'neck1')); parts += [(at(gem(.10, .03, 5, 'cyan', a=.15, seed=i), c0 + aim(ax) @ (R(0, 0, a) @ V(0, -.23, 0)), aim(ax) @ R(0, 0, a) @ R(90, 0, 0)), 'neck1') for i, a in enumerate((-70, 0, 70))]
    lk = at(turn([(.030, -.012), (.046, 0), (.030, .012)], 8, 'gold', (1, 1.5)), (0, 0, 0)); metal(lk, 'gold'); c1 = c0 + V(0, -.16, -.20); parts += [(at(lk, c1 + V(.01 * (i % 2), -.012 * i, -.085 * i), (90, 0, 90 * (i % 2))), 'neck1') for i in range(5)]
if PALE:
    for k, _ in parts: k.a = np.minimum(k.a, .74)
b.one(parts, reach=.16, low=.30, sun=.30)
def life(u, p, s, k=1.0): a = s * 1.1; p.rot('smA', 7 * S(a) * k, 6 * S(a * .7, .2) * k); p.rot('smB', 7 * S(a, .25) * k, 6 * S(a * .7, .5) * k); p.rot('smN', 7 * S(a, .6) * k, 5 * S(a * .7, .8) * k)
def loops(n, k=1.0): return lambda u, p, s: (p.rot('smA', 8 * k * S(u * n), 6 * k * S(u * n, .3)), p.rot('smB', 8 * k * S(u * n, .25), 6 * k * S(u * n, .5)), p.rot('smN', 7 * k * S(u * n, .6), 5 * k * S(u * n, .1)))
def prowl(u, p, s): loops(1)(u, p, s); p.rot('neck1', 9); p.rot('head', -7); p.rot('jaw', 4 + 5 * S(u, .3)); w = S(u); p.rot('chest', 0, 0, 5 * w); p.rot('fUpL', 0); 
b.idle(secs=3.6, low=.03, breath=2.2, also=lambda u, p, s: (loops(2)(u, p, s), p.rot('neck1', 5 + 3 * S(u)), p.rot('jaw', 6 + 6 * S(u * 2, .1)), p.rot('head', 0, 0, 9 * bump(u, .5, .62, .85))))
b.walk(secs=1.25 if not PALE else 1.1, stride=.74 * h, lift=.14, also=prowl, low=.05, tail=14); b.run(secs=.60 if not PALE else .53, stride=1.05 * h, up=.12, arch=20, also=loops(1, 1.6)); b.trot(secs=.72, also=loops(1))
b.bite(secs=.93, reach=.42, also=lambda u, p, s: life(u, p, s, 1.5)); b.claw('attack2', 1.1, also=lambda u, p, s: life(u, p, s, 1.6)); b.pounce('leap', 1.0, also=lambda u, p, s: life(u, p, s, 2)); b.call('cast', 1.7, also=lambda u, p, s: life(u, p, s, 2.5)); PALE and b.call('howl', 2.4, also=lambda u, p, s: life(u, p, s, 2.5)); b.flinch(also=lambda u, p, s: life(u, p, s, 2)); 
def fade(u, p):
    """0 to .30 it crouches and sinks through the ground; .30 to .52 it is gone (the game sets it down behind him); then it bursts up, both paws high, and they fall at .72"""
    k = h; g = key(u, (0, 0), (.10, 1), (.30, 1.0), (.52, 1), (.60, 0), (1, 0)); z = key(u, (0, 0), (.08, -.12), (.30, -1.75), (.52, -1.75), (.62, .30), (.72, -.10), (.80, -.12), (1, 0)); up_ = bump(u, .53, .62, .73); d_ = bump(u, .69, .74, .98); y = key(u, (0, 0), (.52, .5), (.62, .05), (.72, -.45), (.82, -.42), (1, 0)); p.move('root', 0, y * k, z * k); p.move('hips', 0, 0, -.12 * k * g); p.rot('hips', -30 * up_ + 8 * d_); p.rot('chest', 10 * g - 12 * up_ + 10 * d_); p.rot('neck1', 20 * g - 18 * up_ + 16 * d_); p.rot('head', -10 * g + 10 * up_ - 6 * d_); p.rot('jaw', 40 * max(up_, d_ * .7)); b.tail_(p, u * 2, 10, 20 * up_)
    base = np.array([0, y * k, z * k]); reach_ = lambda q: tuple(base + np.array(q[:3]) * k) + (q[3],); F = {}
    for x, s in ((1, 'L'), (-1, 'R')): F['f' + s] = reach_((x * .10 * up_, -.45 * up_ - .38 * d_, .80 * up_, 40 * up_)); F['h' + s] = reach_((0, .15 * up_, 0, 25 * up_))
    b.feet(p, F); life(u, p, u * 1.6, 2.5)
b.clip('fade', 1.7, fade, False); b.fall(also=lambda u, p, s: life(u, p, s, 2))
b.save(OUT)
