"""Four things that stand in boss fights and must be broken: crystal (Skarn), egg (Vexweave), sapling (Elderbark), ice_tomb (Isolde). One hand for all: a light burns within, seen from every side (they stand turned any way), and that is what one strikes at.
Movements: idle (goes round), hit, death (breaks; what lies there afterwards is only husk, its light is gone).   to_strike.py out_folder [names]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cold import *
A_ = args(); OUT = A_[0]; WANT = A_[1:]; ALL = {}
def make(f): ALL[f.__name__] = f; return f
DIR = lambda a, r=1.0, z=0.0: V(math.sin(a) * r, -math.cos(a) * r, z)      # a: 0 is the front
def cutstone(s, seed=0, light='white', deep='#5a34b8', k=1.0):
    """every face its own tone, as on a cut stone"""
    n = s.n if s.n is not None else s.normals(); v = noise(np.round(n[:, 0] * 4) * 2.3 + seed, np.round(n[:, 1] * 4) * 2.9, np.round(n[:, 2] * 4) * 3.1); dye(s, light, ss(.52, .85, v) * .45 * k); dye(s, deep, ss(.46, .12, v) * .40 * k); return s
def shard(P, r, cols, seed=0, n=6, flat=None, up=(0, 0, 1), a=(.80, .45), ends=('flat', 'tip'), light='white', deep='#5a34b8', t0=0.0, t1=1.0, turn_=0.0):
    """a long piece of crystal along P, hard edged, its colours running from its foot to its tip (t0..t1 of them)"""
    P = np.asarray(P, float); s = pipe(P, r, n, len(P) - 1, cols[0], flat, up, turn_, ends); d = unit(P[-1] - P[0]); t = np.clip(((s.p - P[0]) @ d) / np.linalg.norm(P[-1] - P[0]), 0, 1); s = crisp(aurora(s, t0 + (t1 - t0) * t, cols, a), 18); return cutstone(s, seed, light, deep)
def lit(s, a=.03): s.a[:] = a; return s
def flung(p, r, b, u, t0, a, out, z, M, t=.26, up=.10):
    """from t0 on the bone's piece flies outward along a, falls, bounces once and lies at height z, turned by M"""
    k = float(np.clip((u - t0) / t, 0, 1)); 
    if k <= 0: return
    q = .09 * math.sin(math.pi * float(np.clip((u - t0 - t) / .14, 0, 1))); h = r.head[b][2]; d = DIR(a, out * k); p.move(b, d[0], d[1], (z - h) * k * k + up * math.sin(math.pi * k) + q); m = float(ss(0, 1, k)); p.R[b] = orth(np.eye(3) * (1 - m) + M * m) if m < 1 else M
def shaken(u, k=1.0): return k * math.exp(-5 * u) * math.sin(TAU * 3 * u) * float(ss(0, .06, u))
def rests(r, name, but, t0):
    """from t0 on whatever is not carried by the bones `but` lies on the ground"""
    Q, T = r.clips[name]; W = r.parts[0][2]; k = sum(W[r.ix(b)] for b in but) < .5; n = len(Q)
    for f in range(n):
        if f / (n - 1) > t0: T[f, 0, 2] -= np.partition(r.posed(name, f)[k, 2], 6)[6]
def ready(r, name, parts, **how):
    r.one(parts, **{**dict(reach=.35, ground=0.0, ao=.7, low=.40), **how}); return r
def done(r, name):
    q = r.posed('death', len(r.clips['death'][0]) - 1); print('    broken: from %.2f to %.2f m high, %.1f wide' % (q[:, 2].min(), q[:, 2].max(), np.ptp(q[:, 0]))); r.save(OUT + '/%s.glb' % name)
# ---------------------------------------------------------------- Skarn's shield crystal: a tuning fork of rose and blue, for he hums in F; between its prongs hangs the note, a piece of light
@make
def crystal():
    RO, BU = ('#a82fa0', '#e84ab8', '#ff74cc', '#ffb4e8'), ('#5a3fd0', '#3f7dff', '#55c4ff', '#aef0ff'); HC = V(0, 0, 1.42); B = {'root': (None, (0, 0, 0)), 'heart': ('root', HC, HC + V(0, 0, .2), .1), 'ring': ('root', HC, HC + V(0, 0, .2), .1)}
    for s, x in (('L', 1), ('R', -1)): B['top' + s] = ('root', (.47 * x, 0, 1.12), (.47 * x, 0, 1.6), .1)
    FT = [(.55, .36, .82, 24), (1.75, .40, .62, 30), (2.75, .34, .74, 22), (3.75, .38, .58, 32), (4.85, .36, .80, 24), (5.75, .42, .52, 34)]
    for i, (a, d, h, _) in enumerate(FT): B['f%d' % i] = ('root', DIR(a, d, .1), DIR(a, d, .4), .05)
    r = Rig(B); parts = []
    for x, c, h, s in ((1, RO, 2.40, 'L'), (-1, BU, 2.08, 'R')):
        parts += [(shard([(.10 * x, 0, -.12), (.27 * x, 0, .42), (.44 * x, 0, .82), (.47 * x, 0, 1.17)], [.25, .25, .215, .20], c, 3 + x, 6, None, (0, 1, 0), (.90, .82), ('flat', 'flat'), t0=0, t1=.45), 'root'), (shard([(.47 * x, 0, 1.10), (.475 * x, 0, 1.45), (.46 * x, 0, h - .42), (.36 * x, 0, h)], [.205, .215, .165, .012], c, 9 + x, 6, None, (0, 1, 0), (.82, .55), t0=.45, t1=1), 'top' + s)]
    for i, (a, d, h, t) in enumerate(FT): q = splinter(h * 1.25, .135, (RO if i % 2 else BU), 5, (.75, .40), .30, 20 + i); parts.append((cutstone(at(q, DIR(a, d, h * .16), aim(DIR(a, math.sin(math.radians(t)), math.cos(math.radians(t))))), i), 'f%d' % i))
    parts += [(lit(cutstone(at(splinter(.74, .165, ('#ff8a3c', '#ffc84a', '#ffe27a', '#ffb0d8'), 6, (.1, .1), .5, 2), HC), 3, '#fff6c0', '#ff7a5a'), .22), 'heart')]
    halo = [pipe([HC + V(math.cos(t) * .30, math.sin(t) * .30, 0) for t in np.linspace(q, q + 1.55, 5)], .016, 3, 5, '#ffe7a8', ends=('tip', 'tip')) for q in (0, TAU / 3, TAU * 2 / 3)]; parts += [(lit(q, .04), 'ring') for q in halo]
    gold = [metal(crisp(at(turn([(.205, -.075), (.245, -.045), (.245, .045), (.205, .075)], 6, 'gold'), (.47 * x, 0, 1.13), (0, 4 * x, 0)), 40), 'gold') for x in (1, -1)]; parts += [(q, 'root') for q in gold]; ready(r, 'crystal', parts)
    def base(p, u, n=1, z=0.0): p.rot('heart', 0, 360 * n * u); p.move('heart', 0, 0, .045 * S_(u * 2) + z); p.R['ring'] = rx(16) @ rz(-360 * n * u); p.move('ring', 0, 0, .045 * S_(u * 2, -.12) + z)
    def idle(u, p):      # the prongs hum: they lean apart and together a hair, too fast to be a swaying
        base(p, u); k = .8 * S_(u * 12) * (.35 + .65 * bump(u, .1, .4, .8)); p.rot('topL', 0, 0, k); p.rot('topR', 0, 0, -k)
    r.clip('idle', 4.0, idle)
    def hit(u, p): base(p, 0); k = shaken(u, 5); p.rot('topL', 0, 0, k); p.rot('topR', 0, 0, -k); p.move('heart', 0, 0, .10 * bump(u, 0, .15, .8)); p.rot('root', shaken(u, 1.5), 0, shaken(u, -1.5))
    r.clip('hit', .4, hit, False)
    def death(u, p):
        q = bump(u, 0, .12, .24); base(p, 0, z=.25 * q); p.move('heart', 0, 0, -2.6 * float(ss(.20, .42, u))); p.move('ring', 0, 0, -2.6 * float(ss(.16, .36, u))); [p.rot('top' + s, 0, 0, 3 * x * S_(u * 14) * float(ss(0, .1, u) * ss(.3, .2, u))) for s, x in (('L', 1), ('R', -1))]
        flung(p, r, 'topL', u, .16, 1.35, .55, .19, rz(-25) @ ry(96)); flung(p, r, 'topR', u, .22, -1.75, .50, .19, rz(-30) @ ry(-96))
        for i, (a, d, h, t) in enumerate(FT): flung(p, r, 'f%d' % i, u, .18 + .02 * i, a, .30, .12, about(DIR(a + math.pi / 2), 62 - t)) if i % 2 else None
    r.clip('death', 1.2, death, False); done(r, 'crystal')
# ---------------------------------------------------------------- Vexweave's egg: a basket of silk, wound round and round; behind the windows of it goes a small light with eyes
@make
def egg():
    SI, SH, DP, GL = '#e6dcff', '#9a8ee6', '#2a2790', '#5ff6ee'; N = 7; C0 = V(0, 0, .55); prof = lambda t: (.405 * math.sin(math.pi * t) ** .82 * (1 + .13 * math.cos(math.pi * t)), .555 - .515 * math.cos(math.pi * t))
    B = {'root': (None, (0, 0, 0)), 'in': ('root', C0, C0 + V(0, 0, .2), .2), 'light': ('root', C0, C0 + V(0, 0, .2), .1), 'thread': ('root', (0, 0, 0), (0, 0, .2), .05)}
    for i in range(N): a = i / N * TAU; B['b%d' % i] = ('root', DIR(a + .35, .10, .05), DIR(a + .35, .3, .5), .05)
    r = Rig(B); parts = []
    for i in range(N):
        a = i / N * TAU; T = np.linspace(.03, .985, 7); P = [DIR(a + 1.25 * t, prof(t)[0] + .018, prof(t)[1]) for t in T]; w = [.030 + .036 * math.sin(math.pi * t) ** .9 * (1.35 if i % 2 else .8) for t in T]; k = lock(P, w, [.030] * 7, lambda p: (p - C0) * [1, 1, .55], SI, None, 7, .25, 4); k.a[:] = .72; z = k.p[:, 2]; dye(k, SH, ss(.42, .05, z) * .75); dye(k, '#ffc4ea', ss(.80, 1.05, z) * .55); parts.append((k, 'b%d' % i))
    for z0, q in ((.36, 1), (.74, -1)):      # finer threads across
        for i in range(N): a = i / N * TAU; t = math.acos((.555 - z0) / .515) / math.pi; A0 = a + 1.25 * t; parts.append((pipe([DIR(A0 + TAU / N * e, prof(t)[0] + .012, z0 + q * .05 * math.sin(math.pi * e)) for e in (0, .5, 1)], .009, 3, 2, SI, ends=(None, None)), 'b%d' % i))
    m = turn([(prof(t)[0] * .93, prof(t)[1]) for t in np.linspace(.03, .97, 8)], 12, '#2f55d8'); z = m.p[:, 2]; dye(m, DP, ss(.30, .06, z)); dye(m, '#4f9cff', ss(.40, .62, z) * ss(1.0, .7, z) * .8); m.a[:] = .20; parts.append((m, 'in'))
    # the little one: a light with two large eyes and two small, its legs drawn in
    R0 = .405; o = C0 + V(0, -R0 + .010, .02); L = [lit(ball(o, (.125, .050, .135), '#8ffff4', 9, 6), .12)] + [paint_(ball(o + V(x, -.044, z), (q, .012, q * 1.15), DP, 6, 3), DP) for x, z, q in ((.042, .015, .030), (-.042, .015, .030), (.030, .070, .014), (-.030, .070, .014))]
    L += [lit(pipe([o + V(.09 * x, .012, z), o + V(.185 * x, .020, z + .05), o + V(.200 * x, .045, z - .05)], [.017, .014, .006], 3, 2, GL, ends=(None, 'tip')), .05) for x in (1, -1) for z in (.055, -.005, -.065)]; parts += [(q, 'light') for q in L]
    # threads hold it to the floor
    for i in range(6): a = i / 6 * TAU + .3 + .2 * (i % 2); t = .60 + .10 * (i % 3); e = DIR(a, .66 + .07 * (i % 2), -.01); q = DIR(a - .25, prof(t)[0] + .01, prof(t)[1]); parts += [(pipe([q, (q + e) / 2 - V(0, 0, .05), e], [.013, .009, .015], 3, 3, SI, ends=(None, None)), 'thread'), (ball(e, (.075, .075, .022), SI, 6, 3), 'root')]
    parts += [(ball((0, 0, .02), (.24, .24, .045), SH, 9, 3), 'root'), (lock([(0, 0, 1.055), (.03, -.02, 1.10), (.075, -.01, 1.095)], [.035, .026, .006], [.03, .024, .006], (0, 1, 0), SI, '#ffc4ea', 4, .1, 4), 'b0')]; ready(r, 'egg', parts, reach=.14)
    def base(p, u, out=0.0, yaw=0.0, pitch=0.0): p.rot('light', pitch, yaw); [p.move('b%d' % i, *(DIR(i / N * TAU + .35 + .6, out))) for i in range(N)]
    def idle(u, p):      # it goes round in four hurried runs, and looks out between
        n = 4; k = u * n; q = math.floor(k); f = k - q; y = (q + float(ss(.55, .95, f))) * 360 / n; base(p, u, .007 + .007 * S_(u * 4), y, 9 * S_(u * 4, .1)); w = bump(f, .55, .70, .98); p.rot('root', 1.6 * w * S_(f * 4), 0, 1.6 * w * S_(f * 4, .25))
    r.clip('idle', 6.0, idle)
    def hit(u, p): base(p, u, .03 * bump(u, 0, .15, .8), 0, 14 * bump(u, 0, .2, .9)); p.rot('root', shaken(u, 7), 0, shaken(u, 5))
    r.clip('hit', .4, hit, False)
    def death(u, p):      # it bursts, and lies open like a flower
        p.move('in', 0, 0, -1.25 * float(ss(.06, .34, u))); p.move('thread', 0, 0, -1.1 * float(ss(.04, .30, u))); p.rot('light', 0, 200 * u); p.move('light', 0, 0, .45 * math.sin(math.pi * float(np.clip(u / .5, 0, 1))) - 1.6 * float(ss(.26, .55, u)))
        for i in range(N): a = i / N * TAU + .35 + .55; t0 = .05 + .015 * ((i * 3) % N); k = float(ss(t0, t0 + .30, u)); bo = 9 * math.sin(math.pi * float(np.clip((u - t0 - .30) / .22, 0, 1))); p.R['b%d' % i] = about(DIR(a + math.pi / 2), -(-(50 + 6 * (i % 3)) * k + bo)); p.move('b%d' % i, 0, 0, -.02 * k)
    r.clip('death', .9, death, False); done(r, 'egg')
# ---------------------------------------------------------------- Elderbark's sapling: hollow through and through, with his fire in it, and small antlers that begin to bud
@make
def sapling():
    BK, SH, BL, MS, MG, GL, WH, RO, IN = '#ffc9a0', '#b0607c', '#fff2da', '#2fae9c', '#94f0bc', '#48c8ff', '#dffcff', '#ff7fb8', '#3a2a6c'; HC = V(0, 0, .44); FC = V(0, 0, .80)
    r = Rig({'root': (None, (0, 0, 0)), 'trunk': ('root', (0, 0, .16), (0, 0, .62), .2), 'head': ('trunk', (0, 0, .64), (0, 0, .98), .18), 'eyes': ('head', FC, FC + V(0, -.1, 0), .05), 'brow': ('head', FC + V(0, -.16, .10), FC + V(0, -.2, .10), .05), 'antL': ('head', (.09, 0, 1.0), (.3, 0, 1.3), .05), 'antR': ('head', (-.09, 0, 1.0), (-.3, 0, 1.3), .05), 'fire': ('root', (0, 0, .28), (0, 0, .6), .05), 'fire1': ('fire', (0, 0, .42), (0, 0, .6), .05), 'fall0': ('head', (.02, .06, 1.06), (.02, .06, 1.2), .05)}); r.noskin |= {'eyes', 'brow', 'antL', 'antR', 'fire', 'fire1', 'fall0'}; parts = []
    f = Field(V(-.60, -.60, -.10), V(.60, .60, 1.25), .030); f.chain([(0, 0, .06), (0, .0, .30), (.01, .01, .60), (0, .0, .84), (-.01, .02, 1.04)], [.215, .245, .205, .190, .115], .08)
    for i in range(5): a = i / 5 * TAU + .55; d = 1 + .22 * (i % 2); f.chain([DIR(a, .10, .16), DIR(a + .10, .27 * d, .075), DIR(a + .28, .42 * d, .0)], [.115, .070, .030], .07)
    f.push(lambda X, Y, Z: .020 * np.cos(np.arctan2(Y, X) * 7 + Z * 6 + 2 * noise(X * 4, Y * 4, Z * 3)) * ss(.95, .6, Z))
    f.ell(HC, (.115, .60, .165), .03, cut=True); f.ell(HC + V(0, 0, .0), (.60, .085, .10), .03, cut=True); [f.ell(FC + V(.088 * x, -.17, .015), (.062, .080, .070), .02, cut=True) for x in (1, -1)]; f.ell(FC + V(0, -.19, -.085), (.036, .05, .032), .02)
    t = blob(f, 590, BK, 1); p = t.p; n = t.normals(); dye(t, SH, ss(.45, .15, noise(np.arctan2(p[:, 1], p[:, 0]) * 3, p[:, 2] * 1.5, 3.0)) * .7); dye(t, BL, ss(.55, .85, noise(np.arctan2(p[:, 1], p[:, 0]) * 3 + 9, p[:, 2] * 1.5, 7.0)) * .6); dye(t, SH, ss(.16, .02, p[:, 2]) * .45)
    q = ((p - HC) / [.135, 1, .185]); e = np.sqrt(q[:, 0] ** 2 + q[:, 2] ** 2); e2 = np.sqrt((p[:, 1] / .105) ** 2 + ((p[:, 2] - HC[2]) / .12) ** 2); inn = np.maximum(ss(1.12, .92, e), ss(1.12, .92, e2)); dye(t, GL, inn * .9); t.a = .74 - .56 * inn; so = np.max([np.exp(-(((p - FC - V(.088 * x, -.15, .015)) ** 2).sum(1)) / .0026) for x in (1, -1)], 0); dye(t, IN, so * .9); mo = ss(.35, .8, n[:, 2] + (noise(p[:, 0] * 6, p[:, 1] * 6, p[:, 2] * 5) - .5) * 1.1) * ss(.3, .5, np.abs(p[:, 2] - HC[2]) * 2 + .1); dye(t, MS, mo * .9); parts.append((t, r.smooth(t, r.weigh(t.p, ['root', 'trunk', 'head'], .06), 3)))
    parts += [(lit(ball(FC + V(.088 * x, -.128, .012), (.047, .030, .055), '#8ff0ff', 7, 5), .0), 'eyes') for x in (1, -1)] + [(paint_(ball(FC + V(.083 * x, -.151, .006), (.015, .008, .021), IN, 5, 3), IN), 'eyes') for x in (1, -1)]
    parts += [(lock([FC + V(.022 * x, -.20, .098), FC + V(.09 * x, -.205, .118), FC + V(.185 * x, -.15, .070)], [.026, .034, .008], [.026, .028, .008], (0, 0, 1), MS, MG, 4, .2, 4), 'brow') for x in (1, -1)]
    parts += [(lit(q, .02), b) for q, b in ((flame(.33, .098, (WH, GL, '#2a6cff'), 1, 6), 'fire'), (flame(.17, .055, (WH, '#a8f4ff', GL), 4, 5), 'fire1'))]; parts[-2][0].p += HC - V(0, 0, .17); parts[-1][0].p += HC + V(.02, 0, -.14)
    g = rng(5)
    for s, x in (('L', 1), ('R', -1)):      # antlers with buds of light, a few leaves
        P = [V(.05 * x, .01, .96), V(.16 * x, .02, 1.12), V(.30 * x, .03, 1.20), V((.36 + .03 * x) * x, .02, 1.33 - .05 * (x < 0))]; parts += [(pipe(P, [.045, .032, .024, .010], 5, 5, BK, ends=(None, 'tip')), 'ant' + s), (pipe([P[1], P[1] + V(.02 * x, -.03, .14), P[1] + V(-.02 * x, -.03, .23)], [.024, .018, .008], 4, 3, BK, ends=(None, 'tip')), 'ant' + s)]
        for c, k in ((P[3], 1.0), (P[1] + V(-.02 * x, -.03, .24), .8)): parts.append((lit(ball(c, (.040 * k, .040 * k, .058 * k), '#8ff0ff', 5, 4), .02), 'ant' + s))
        for i, (c, cc) in enumerate(((P[2], MG), (P[2] + V(.03 * x, 0, .08), RO), (P[1] + V(.05 * x, 0, .03), MS), (P[1] + V(0, -.03, .13), MG))): L = leaf(.17, .080, cc, .3, .3, 3, None, .45, 0); parts.append((at(L, c, R(-25 + 18 * i, 0, 90 * x + g.uniform(-60, 60))), 'ant' + s))
    for i in range(3): L = leaf(.18, .085, (MG, RO, MS)[i], .35, .3, 3, None, .45, 0); parts.append((at(L, (.02, .06, 1.08), R(-35, 0, 120 * i + 20)), 'fall0'))
    ready(r, 'sapling', parts, reach=.25)
    def base(p, u, k=1.0): p.rot('trunk', 1.5 * S_(u * 2) * k, 0, 4 * S_(u) * k); p.rot('head', -1.5 * S_(u * 2, -.1) * k, 9 * S_(u, .2) * k, -5 * S_(u, -.06) * k); [p.rot('ant' + s, 3 * S_(u * 2, -.15), 0, 3 * S_(u * 2, -.2 + .1 * x)) for s, x in (('L', 1), ('R', -1))]; p.move('fire', .010 * S_(u * 6), 0, .014 * S_(u * 9)); p.rot('fire', 0, 0, 5 * S_(u * 7)); p.rot('fire1', 0, 0, 12 * S_(u * 11, .3)); p.move('fire1', 0, 0, .020 * S_(u * 8))
    def eyes(p, k): p.move('eyes', 0, .075 * k, 0); p.move('brow', 0, 0, -.045 * k)
    def idle(u, p): base(p, u); eyes(p, bump(u, .28, .31, .35) + bump(u, .74, .77, .81))
    r.clip('idle', 4.0, idle)
    def hit(u, p): base(p, 0); q = bump(u, 0, .15, .9); p.rot('trunk', -14 * q, 0, shaken(u, 6)); p.rot('head', -10 * q); [p.rot('ant' + s, -12 * q) for s in 'LR']; eyes(p, q)
    r.clip('hit', .4, hit, False)
    def death(u, p):      # the fire goes out into the ground, the eyes close, and it tips over, roots and all
        base(p, 0); k = float(ss(.24, .66, u)) ** 1.6; b = math.sin(math.pi * float(np.clip((u - .66) / .16, 0, 1))); a = -86 * k + 7 * b; q = V(0, .30, 0); M = rx(a) ; p.R['root'] = M; d = q - M @ q; p.move('root', *d); eyes(p, float(ss(.10, .22, u))); p.rot('trunk', 8 * bump(u, 0, .14, .34) - 8 * k); p.rot('head', 10 * bump(u, 0, .16, .36) - 6 * b)
        p.t['fire'] = M.T @ V(0, 0, -.9 * float(ss(.10, .30, u))); [p.rot('ant' + s, 14 * b) for s in 'LR']
    r.clip('death', 1.3, death, False); rests(r, 'death', ('fire', 'fire1'), .30); done(r, 'sapling')
# ---------------------------------------------------------------- Isolde's tomb: six blades of clear ice shut like a bud, room for one within; through the gaps one sees him, and every blade has a crack where the light comes through
@make
def ice_tomb():
    IC = ('#3a5ce8', '#3fa0ff', '#72d8ff', '#c4f6ff'); N = 6; g = rng(4); H = [2.40, 2.16, 2.32, 2.10, 2.36, 2.20]; A = [i / N * TAU + math.pi / N for i in range(N)]
    B = {'root': (None, (0, 0, 0))}
    for i, a in enumerate(A): B['lo%d' % i] = ('root', DIR(a, .62, .02), DIR(a, .66, 1.0), .1); B['up%d' % i] = ('root', DIR(a, .60, 1.45), DIR(a, .3, 2.0), .1)
    r = Rig(B); parts = []
    for i, a in enumerate(A):
        h = H[i]; k = dict(flat=.42, up=DIR(a), n=6, deep='#2f55d8'); lo = shard([DIR(a, .60, -.12), DIR(a, .665, .45), DIR(a, .665, .95), DIR(a, .60, 1.42)], [.235, .275, .275, .235], IC, i, a=(.90, .80), ends=('flat', 'flat'), t0=0, t1=.58, **k); up_ = shard([DIR(a, .605, 1.38), DIR(a, .52, 1.70), DIR(a, .34, h - .26), DIR(a, .10, h)], [.240, .215, .130, .012], IC, 10 + i, a=(.80, .62), t0=.58, t1=1, **k); parts += [(lo, 'lo%d' % i), (up_, 'up%d' % i)]
        # the crack
        e = V(math.cos(a), math.sin(a), 0); w = [(-.05, 1.36), (.055, 1.12), (-.03, .92), (.06, .70), (.0, .44)] if i % 2 else [(.06, 1.36), (-.04, 1.16), (.05, .90), (-.02, .66), (-.07, .50)]; parts.append((lit(pipe([DIR(a, .662 + .117 - .055 * abs(z - .7) ** 2, z) + e * x for x, z in w], [.004, .020, .026, .018, .004], 3, 4, '#ffffff', ends=('tip', 'tip')), .0), 'lo%d' % i))
    for i in range(N): a = A[i] + math.pi / N + g.uniform(-.1, .1); q = splinter(.62 + .2 * (i % 2), .11, IC, 5, (.7, .4), .3, 30 + i); parts.append((cutstone(at(q, DIR(a, .70, .10), aim(DIR(a, .42, 1))), i, deep='#2f55d8'), 'root'))
    parts.append((dye(ball((0, 0, .0), (.80, .80, .055), SNOW, 12, 3), '#9deaff', .35), 'root')); ready(r, 'ice_tomb', parts)
    def breathe(p, k): 
        for i, a in enumerate(A): d = DIR(a, .012 * k * (1 + .5 * (i % 2))); p.move('lo%d' % i, *d); p.move('up%d' % i, *(d * 1.6))
    def idle(u, p): breathe(p, S_(u * 2)); [p.rot('up%d' % i, .5 * S_(u * 2, i / N), 0, .5 * S_(u * 2, i / N + .25)) for i in range(N)]
    r.clip('idle', 4.0, idle)
    def hit(u, p): breathe(p, 4 * bump(u, 0, .14, .8)); p.rot('root', shaken(u, 2), 0, shaken(u, -2)); [p.rot('up%d' % i, shaken(u, 4), 0, shaken(u, -3)) for i in range(N)]
    r.clip('hit', .4, hit, False)
    def death(u, p):
        breathe(p, 6 * bump(u, 0, .10, .3))
        for i, a in enumerate(A):
            t0 = .08 + .02 * ((i * 5) % N); T = DIR(a + math.pi / 2); flung(p, r, 'up%d' % i, u, t0, a + (.35 if i % 2 else -.3), .55 + .12 * (i % 3), .16, rz(g_[i]) @ about(T, 118), .24, .22); k = float(ss(t0 + .06, t0 + .36, u)); b = math.sin(math.pi * float(np.clip((u - t0 - .36) / .16, 0, 1))); p.R['lo%d' % i] = about(T, (86 if i % 3 else 38) * k - 6 * b); p.move('lo%d' % i, *(DIR(a, .10 * k)))
            if i % 3: p.move('lo%d' % i, 0, 0, .09 * k)
    g_ = [18, -26, 34, -12, 22, -30]; r.clip('death', 1.1, death, False); done(r, 'ice_tomb')
for n, f in ALL.items():
    if not WANT or n in WANT: print(n); f()
