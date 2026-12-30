"""The great dragons on four legs with wings: four.py's beast with a third joint in the neck, wings on bones (night.Wing), a head with a jaw of its own, and movements a wolf does not have.
    b = Dragon(h=4, long=3.6, wide=.62, neck=(2.3, 1.9), head=1.35, tail=(5.2, 7), span=1.0, fingers=4)
    b.trunk(tris, col, ...)  b.membranes(paint, ...)  b.fingers(col)  b.spines(...)  b.skull(style)
    movements: b.rest() b.stride() b.gallop() b.maul() b.rake() b.breathe() b.tailsweep() b.gale() b.soar('fly') b.soar('glide') b.roar() b.wince() b.die()"""
from night import *; from four import *
class Dragon(Four):
    def __init__(b, h=4.0, long=3.6, wide=.62, neck=(2.3, 1.9), head=1.35, tail=(5.2, 7), span=1.0, nf=4, bend_=1.0, **k):
        super().__init__(h=h, long=long, wide=wide, neck=neck, head=head, tail=tail, **k); F_, U = neck; n0 = b.head['neck1'].copy(); n3 = b.head['head'].copy(); Q = lambda f, u: n0 + V(0, -f * F_, u * U)
        q1, q2 = Q(.40, .22 * bend_ + .22 * (1 - bend_)), Q(.62, .66); o = {}
        for n, v in b.bones.items():
            o[n] = v
            if n == 'neck2': o['neck3'] = ('neck2', tuple(q2)); b.head['neck3'] = q2; b.tip['neck3'] = n3; b.rad['neck3'] = .085 * h * b.th
        o['neck2'] = ('neck1', tuple(q1)); b.head['neck2'] = q1; b.tip['neck1'] = q1; b.tip['neck2'] = q2; o['head'] = ('neck3', o['head'][1]); b.bones = o; b.order = list(o); b.J = b.head
        S0 = b.head['chest'] * [0, 1, 0] + V(.17 * h, -.10 * long, 1.04 * h); a = span * h; E = S0 + V(.42, .20, .16) * a; W = E + V(.52, -.34, .08) * a; ends = {4: [(1.10, .10, -.06), (1.02, .66, -.12), (.62, 1.06, -.18), (.08, 1.12, -.22)], 5: [(1.16, .04, -.04), (1.16, .50, -.10), (.88, .92, -.16), (.46, 1.16, -.20), (.0, 1.10, -.24)]}[nf]; pts = dict(S=S0, E=E, W=W)
        for i, e in enumerate(ends): e = V(*e) * a; pts['F%d' % (i + 1)] = W + e; pts['M%d' % (i + 1)] = W + e * .5 + V(.05 * (1 - i / nf), -.05, .05) * a
        b.span = span; b.nf = nf; b.w = Wing(b, 'chest', pts, nf, .05 * h); n = 'fin%d' % nf; b.wing_bones = [q + s for q in [x[0] for x in b.w.B] for s in 'LR']
        b.w.set('spread', **{q: (b.w.rest[q][:, 0], b.w.rest[q][:, 1]) for q in b.w.rest})
        b.w.set('fold', wing=((.26, .70, .46), (1, -.25, .1)), fore=((.10, -.82, .42), (1, .10, .1)), fin1=((.10, .94, -.26), (1, -.1, .1)), **{n: ((.02, .82, -.55), (1, 0, .05))})
        b.w.set('half', wing=((.70, .30, .66), (-.50, -.30, .80)), fore=((.62, -.36, .72), (-.55, -.25, .80)), fin1=((.70, .50, .42), (-.50, -.10, .85)), **{n: ((.10, .92, -.30), (-.1, .30, .95))})
        b.w.set('mantle', wing=((.72, .20, .68), (-.55, -.62, .60)), fore=((.70, .10, .82), (-.55, -.72, .55)), fin1=((.72, .30, .72), (-.45, -.80, .40)), **{n: ((.22, .60, -.80), (.30, -.80, .55))})
        b.w.set('down', wing=((.86, .10, -.34), (.38, .05, .92)), fore=((.88, -.28, -.40), (.42, .0, .90)), fin1=((.90, .10, -.52), (.50, .05, .85)), **{n: ((.12, .90, -.36), (.05, .35, .92))})
        b.w.set('veil', wing=((.70, -.60, .38), (.30, -.05, .95)), fore=((-.28, -.95, .12), (.75, -.15, .65)), fin1=((-.55, -.25, -.80), (.10, -.97, .20)), **{n: ((.20, .55, -.82), (.97, -.20, .10))})      # drawn about itself like a curtain
        b.w.set('tuck', wing=((.62, .30, .52), (-.4, .1, .9)), fore=((.70, -.50, .22), (-.2, .1, 1)), fin1=((.55, .84, -.05), (0, .1, 1)), **{n: ((-.10, .98, -.2), (.1, .1, 1))})
    # ------------------------------------------------ flesh
    def trunk(b, tris, col, neck=(.150, .118, .100, .088, .086), tail=.120, vox=.0165, more=None, deep=1.0, **k):
        def m2(f, b_):
            J, T = b.J, b.h * b.th; N = [J['chest'] + V(0, -.18 * b.len, -.02 * b.h), J['neck1'], J['neck2'], J['neck3'], J['head'] + V(0, .02, -.03 * b.h)]; f.chain(N, [q * T for q in neck], .05 * T); Q = [J['hips'] + V(0, .16 * b.len, -.02 * b.h)] + [J['tail%d' % (i + 1)] for i in range(b.nt)] + [b.tip['tail%d' % b.nt]]; n = len(Q); f.chain(Q, [tail * T * (1.25 if i == 0 else (1 - (i - 1) / (n - 2)) ** .8 * .97 + .03) for i in range(n)], .06 * T); f.ell(J['chest'] + V(0, -.26 * b.len, -.15 * b.h), np.array([.155, .19, .20]) * T * deep, .06 * T)
            for x in (1, -1): S0 = b.w.pts['S'] * [x, 1, 1]; f.ell(S0 + V(-.05 * x, .02, -.03) * b.h, np.array([.085, .16, .085]) * T, .05 * T)
            if more: more(f, b)
        s = b.flesh(tris, col, neck=.55, vox=vox * b.h, more=m2, **k); return s
    def plates(b, s, col, under=None, n=30, start=.05):
        """the broad scales of throat and belly: a paler band below, with bars across it"""
        p, nn = s.p, s.normals(); J = b.J; y = p[:, 1]; low = ss(-.35, -.72, nn[:, 2] + .55 * np.minimum(0, nn[:, 1] + .2)) * ss(.42 * b.h, .50 * b.h, p[:, 2] + 0 * y) if under is None else under; dye(s, col, low * .95); q = np.arange(len(p)); bars = ss(.55, .95, np.sin((y * 1.0 + p[:, 2] * -.55 * ss(-.5 * b.len, -.8 * b.len, y)) * TAU * n / (b.len + 4))); dye(s, tone(C(col), .80, 1.2, -18), bars * low * .75); return low
    def weights(b, s, tau=None, n=3): return b.smooth(s, b.weigh(s, but=('jaw', 'head', 'earL', 'earR', *b.wing_bones), tau=tau), n)
    # ------------------------------------------------ wings
    def fpt(b, i, t):
        W, M, F_ = b.w.pts['W'], b.w.pts['M%d' % i], b.w.pts['F%d' % i]; return lerp(W, M, t * 2) if t < .5 else lerp(M, F_, t * 2 - 1)
    def _fw(b, i, t): k = float(ss(.40, .60, t)); return {'fin%dL' % i: 1 - k, 'tin%dL' % i: k}
    def membranes(b, nu=7, nv=4, scallop=.16, sag=.035, paint=None, tear=None):
        """the left wing's skin and its twin's: [(skin, weights)]; paint(s): s.u 0 at the wrist .. 1 at the hem, s.v across, s.rib how near a finger, s.pan which panel"""
        h = b.h * b.span; O = []; n = b.nf; P = b.w.pts; bk = b.J['hips'] * [0, 1, 1] + V(.13 * b.h, -.05 * b.len, .06 * b.h)
        def sheet(net, wts, pan, hem):
            m, k = net.shape[:2]; i, j = np.meshgrid(np.arange(m - 1), np.arange(k - 1), indexing='ij'); a = (i * k + j).ravel(); f = np.concatenate([np.stack([a, a + k, a + k + 1], 1), np.stack([a, a + k + 1, a + 1], 1)]); s = Skin(net.reshape(-1, 3), f); s = paint_(s, 'violet')
            if s.normals()[:, 2].mean() < 0: s.f = s.f[:, ::-1]; s.n = None; s.normals()
            U, V_ = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, k), indexing='ij'); s.u, s.v = U.ravel(), V_.ravel(); s.rib = np.abs(s.v - .5) * 2; s.pan = pan; W = np.zeros((len(b.order), len(s.p)))
            for q, d in enumerate(wts):
                for nm, w in d.items(): W[b.ix(nm), q] += w
            if paint: paint(s)
            O.append((s, W / W.sum(0))); t = mirror(s); X = np.zeros_like(W)
            for i_, nm in enumerate(b.order): j_ = b.ix(nm[:-1] + 'R') if nm.endswith('L') and nm[:-1] + 'R' in b.bones else i_; X[j_] += O[-1][1][i_]
            O.append((t, X))
        for i in range(1, n):      # between the fingers
            net, wt = [], []
            for u in np.linspace(.04, 1, nu):
                r = []
                for v in np.linspace(0, 1, nv + 1): sc = 1 - scallop * math.sin(math.pi * v) * u ** 1.5 - (tear(i, v) * u ** 2 if tear else 0); q = lerp(b.fpt(i, u * sc), b.fpt(i + 1, u * sc), v); q = q - V(0, 0, sag * h * math.sin(math.pi * v) * math.sin(math.pi * min(1, u * .8 + .1))); r.append(q); d = {}; [d.__setitem__(k_, d.get(k_, 0) + w * (1 - v)) for k_, w in b._fw(i, u).items()]; [d.__setitem__(k_, d.get(k_, 0) + w * v) for k_, w in b._fw(i + 1, u).items()]; wt.append(d)
                net.append(r)
            sheet(np.array(net), wt, i, None)
        S0, E, W = P['S'], P['E'], P['W']; net, wt = [], []; nv2 = nv * 2 + 1      # from arm to body
        for u in np.linspace(0, 1, nu):
            r = []
            for v in np.linspace(0, 1, nv2 + 1):
                arm = lerp(S0, E, v * 2) if v < .5 else lerp(E, W, v * 2 - 1); trail = lerp(bk, b.fpt(n, 1), v); sc = 1 - scallop * 1.25 * math.sin(math.pi * v) * u ** 1.5 - (tear(n, v) * u ** 2 if tear else 0); uu = u * sc; q = lerp(arm, trail, uu) + v * (b.fpt(n, uu) - lerp(W, b.fpt(n, 1), uu)); q = q - V(0, 0, sag * 1.4 * h * math.sin(math.pi * v) * math.sin(math.pi * min(1, u * .8 + .1))); r.append(q); d = {}; k = float(ss(.40, .60, v)); add = lambda nm, w: d.__setitem__(nm, d.get(nm, 0) + w)
                e = float(ss(0, .55, uu)); body = (1 - v) ** 1.25 * e; fin = v * e; arm_ = max(0, 1 - body - fin); add('wingL', arm_ * (1 - k)); add('foreL', arm_ * k); add('chest' if u < .4 else 'spine', body * .6 + 1e-6); add('hips', body * .4 * u); [add(k_, w * fin) for k_, w in b._fw(n, uu).items()]
                wt.append(d)
            net.append(r)
        sheet(np.array(net), wt, n, None); net, wt = [], []
        for v in np.linspace(0, 1, 5):      # before the elbow
            a = lerp(S0 + V(0, -.05, .02) * h, W, v); c = lerp(S0, E, v * 2) if v < .5 else lerp(E, W, v * 2 - 1); r = []
            for u in (0, .5, 1): r.append(lerp(c, a + V(0, .05, -.01) * h * math.sin(math.pi * v), u)); k = float(ss(.35, .65, v)); wt.append({'wingL': 1 - k, 'foreL': k})
            net.append(r)
        sheet(np.array(net), wt, 0, None); return O
    def ribs(b, col, r=.030, tip=None, n=7, claw='bone', knob=True):
        """arm, fingers and the thumb's claw, both sides"""
        h = b.h * b.span; P = b.w.pts; L = []; arm = pipe([P['S'] - V(.06, 0, .02) * h, lerp(P['S'], P['E'], .5) + V(0, 0, .01) * h, P['E']], [r * 3.0 * h, r * 2.3 * h, r * 1.7 * h], n + 2, 5, col); L.append((arm, {'wingL': 1})); L.append((pipe([P['E'], lerp(P['E'], P['W'], .35), P['W']], [r * 1.75 * h, r * 1.75 * h, r * 1.25 * h], n + 1, 5, col), {'foreL': 1}))
        if knob: L += [(ball(P['E'], r * 1.95 * h, col, 8, 6), {'wingL': .5, 'foreL': .5}), (ball(P['W'], r * 1.55 * h, col, 8, 6), {'foreL': 1})]
        for i in range(1, b.nf + 1):
            T = np.linspace(0, 1.03, 8); f = pipe([b.fpt(i, min(t, 1)) + (b.fpt(i, 1) - b.fpt(i, .9)) * max(0, t - 1) * 10 for t in T], [r * h * q for q in (1.0, .88, .78, .72, .66, .5, .36, .16)], n, 9, col, ends=('round', 'tip')); t = np.clip(((f.p - P['W']) @ (P['F%d' % i] - P['W'])) / ((P['F%d' % i] - P['W']) @ (P['F%d' % i] - P['W'])), 0, 1); f.t = t
            if tip: dye(f, tip, ss(.35, 1, t))
            k = ss(.42, .58, t); L.append((f, {'fin%dL' % i: 1 - k, 'tin%dL' % i: k}))
        c = P['W']; L.append((horn([c, c + V(.10, -.14, .06) * h, c + V(.10, -.26, -.04) * h], r * 1.3 * h, 7, claw, 6), {'foreL': 1})); O = []
        for s, d in L: O.append((s, b.share(s, d))); O.append((mirror(s), b.share(s, {k[:-1] + 'R': v for k, v in d.items()})))
        return O
    def backline(b, n, y0=None, y1=None):
        """points along the back from the skull to the tail's end: [(place, outward, along, bone, 0..1)]"""
        J = b.J; Q = [J['head'] + V(0, .10 * b.hd, .10 * b.hd), J['neck3'], J['neck2'], J['neck1'], J['chest'], J['spine'], J['hips']] + [J['tail%d' % (i + 1)] for i in range(b.nt)] + [b.tip['tail%d' % b.nt]]; B = ['neck3', 'neck2', 'neck1', 'chest', 'spine', 'hips', 'hips'] + ['tail%d' % (i + 1) for i in range(b.nt)]; Q = np.array(Q); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); o = []
        for t in np.linspace(.0, .985, n): d = t * l[-1]; i = min(len(Q) - 2, int(np.searchsorted(l, d, 'right') - 1)); k = (d - l[i]) / (l[i + 1] - l[i]); c = lerp(Q[i], Q[i + 1], k); a = unit(Q[i + 1] - Q[i]); up_ = unit(V(0, 0, 1) - a * a[2]); o.append((c, up_, a, B[i], t))
        return o
    def onto(b, s, c, up_, al, wide=.07):
        """where the line from c (within) along up_ leaves the body s: things on the back stand on the skin, not in it"""
        q = s.p - c; h = q @ up_; a = q @ al; l = np.linalg.norm(q - h[:, None] * up_ - a[:, None] * al, axis=1); m = (np.abs(a) < wide * b.h * b.th) & (l < wide * b.h * b.th) & (h > 0); return c + up_ * (h[m].max() if m.any() else 0)
    def tailend(b, s):
        """where the flesh of the tail really ends, and which way it points"""
        e = b.tip['tail%d' % b.nt]; d = unit(e - b.J['tail%d' % b.nt]); q = s.p - e; m = np.linalg.norm(q - (q @ d)[:, None] * d, axis=1) < .12 * b.h; return e + d * (q[m] @ d).max(), d
    # ------------------------------------------------ movements; w: the wing's pose
    def necks(b, p, a1=0, a2=0, a3=0, hd=0, yaw=0, roll=0): p.rot('neck1', a1, yaw * .25); p.rot('neck2', a2, yaw * .25); p.rot('neck3', a3, yaw * .25); p.rot('head', hd, yaw * .25, roll)
    def rest(b, secs=5.0, also=None):
        def f(u, p):
            k = b.h; q = S(u); p.move('hips', 0, 0, k * .008 * q); p.rot('hips', .5 * q); p.rot('chest', -1.6 * S(u, .06)); b.necks(p, 3 * S(u, .1), -4 * S(u, .16), 3 * S(u, .22), 3 * S(u, .3), 26 * S(u, .05) * .8, 4 * S(u, .2)); p.rot('jaw', 3 + 3 * S(u, .1)); b.tail_(p, u, 8, 4, .09); r = bump(u, .55, .63, .80); b.w.pose(p, {'fold': 1 - .30 * r, 'half': .30 * r}, flap=1.6 * S(u, .1) + 5 * r); p.rot('earL', 8 * S(u, .3)); p.rot('earR', 8 * S(u, .3)); b.feet(p)
            if also: also(u, p, u * secs)
        b.clip('idle', secs, f)
    def stride(b, name='walk', secs=2.1, stride=None, also=None, wing=('fold', 'half', .12), low=.02, **k):
        def a(u, p, s): b.w.pose(p, {wing[0]: 1 - wing[2], wing[1]: wing[2]}, flap=2.5 * S(u * 2)); p.rot('neck3', 2 * S(u * 2, .1), 4 * S(u)); also and also(u, p, s)
        b.walk(name, secs, stride or .60 * b.h, also=a, low=low, lift=.10, **k)
    def gallop(b, name='run', secs=.98, stride=None, also=None):
        """a heavy trot with the wings half open, beating with it"""
        def a(u, p, s): b.w.pose(p, {'half': .45, 'fold': .55}, flap=9 * S(u * 2, .1)); p.rot('neck1', 10); p.rot('neck2', 8); p.rot('neck3', 0, 0); p.rot('head', -10); p.rot('jaw', 9); also and also(u, p, s)
        b.gait(name, secs, stride or .80 * b.h, {'hL': 0, 'fR': .0, 'hR': .5, 'fL': .5}, .46, .17, .035, 2, 1.5, 3, also=a, tail=8, tup=20)
    def maul(b, name='attack', secs=1.5, hit=.46, reach=.22, also=None):
        """the neck drawn back like a bow, the bite"""
        def f(u, p):
            k = b.h; g = key(u, (0, 0), (hit * .62, 1), (hit * .84, .75), (hit, 0), (1, 0)); s = key(u, (0, 0), (hit * .72, 0), (hit, 1), (hit + .12, .92), (1, 0)); p.move('hips', 0, .05 * k * g - reach * k * s, -.05 * k * g - .05 * k * s); p.rot('hips', -4 * g + 6 * s); p.rot('chest', -4 * g + 6 * s); b.necks(p, -20 * g + 34 * s, -24 * g + 22 * s, 6 * g + 4 * s, 26 * g - 34 * s, 0, 12 * bump(u, hit * .9, hit + .10, hit + .35)); p.rot('jaw', 38 * key(u, (0, 0), (hit * .5, .4), (hit * .92, 1), (hit + .03, .05), (1, 0))); b.tail_(p, u, 7, 10 * g + 8 * s); m = max(g, s); b.w.pose(p, {'fold': 1 - .75 * m, 'half': .75 * m}, flap=14 * g - 10 * s); q = s * reach * k * .8; b.feet(p, {'fL': (0, -q, bump(u, hit * .6, hit * .8, hit) * .10 * k, 0), 'fR': (0, -q * .4, 0, 10 * s), 'hL': (0, 0, 0, 14 * s), 'hR': (0, 0, 0, 20 * s)})
            if also: also(u, p, u * secs)
        b.clip(name, secs, f, False)
    def rake(b, name='attack2', secs=1.6, hit=.5, also=None):
        b.claw(name, secs, side='R', hit=hit, also=lambda u, p, s: (b.w.pose(p, {'fold': 1 - .8 * bump(u, .02, hit * .7, 1), 'half': .8 * bump(u, .02, hit * .7, 1)}, flap=12 * bump(u, .1, hit * .7, hit + .1)), p.rot('neck2', -8 * bump(u, 0, hit * .6, hit + .1)), also and also(u, p, s)))
    def breathe(b, name='dragon_breath', secs=3.4, a=.24, c=.80, wide=24, also=None):
        """draws in (to a), breathes from a to c while the head goes over from its right to its left, shuts"""
        def f(u, p):
            k = b.h; g = key(u, (0, 0), (a * .75, 1), (a, 0), (1, 0)); s = key(u, (0, 0), (a * .8, 0), (a + .03, 1), (c, 1), (c + .1, 0), (1, 0)); y = wide * key(u, (0, 0), (a, -1), (c, 1), (1, 0)) * (1 if u > a * .4 else ss(0, a * .4, u)); p.move('hips', 0, .05 * k * g - .06 * k * s, -.05 * k * g - .06 * k * s); p.rot('hips', -5 * g + 3 * s, y * .10); p.rot('chest', -8 * g + 5 * s, y * .15); sh = S(u * 26) * s; b.necks(p, -22 * g + 16 * s, -18 * g + 22 * s, -4 * g + 10 * s, 20 * g - 22 * s + .8 * sh, y * 2.2); p.rot('jaw', 10 * g + 40 * s + 1.5 * sh); b.tail_(p, u * 1.4, 7, 12 * s); m = max(g, s); b.w.pose(p, {'fold': 1 - m, 'mantle': m}, flap=6 * g + 2 * S(u * 6) * s); p.rot('earL', 24 * m); p.rot('earR', 24 * m); b.feet(p)
            if also: also(u, p, u * secs)
        b.clip(name, secs, f, False)
    def breathing(b, name='dragon_breath_loop', secs=1.2, also=None):
        """only the breath, held straight ahead, going round: the game turns the dragon itself"""
        def f(u, p):
            k = b.h; sh = S(u * 24); p.move('hips', 0, -.06 * k, -.06 * k + .008 * k * S(u)); p.rot('hips', 3); p.rot('chest', 5); b.necks(p, 16 + S(u), 22 + S(u, .2), 10, -22 + .8 * sh, 0); p.rot('jaw', 40 + 1.5 * sh); b.tail_(p, u, 7, 12); b.w.pose(p, {'mantle': 1.0}, flap=2 * S(u * 3)); p.rot('earL', 24); p.rot('earR', 24); b.feet(p)
            if also: also(u, p, u * secs)
        b.clip(name, secs, f)
    def tailsweep(b, name='tail_sweep', secs=2.0, hit=.50, also=None):
        """looks back over its shoulder, gathers the tail to its right, and whips it round to its left"""
        def f(u, p):
            k = b.h; g = key(u, (0, 0), (hit * .62, 1), (hit * .80, .9), (hit * 1.15, -1), (hit * 1.35, -.95), (1, 0)); lo = bump(u, .0, hit, .95); p.move('hips', .06 * k * g, 0, -.10 * k * lo); p.rot('hips', -3 * lo, -20 * g); p.rot('spine', 0, 8 * g); p.rot('chest', 4 * lo, 12 * g); b.necks(p, 6 * lo, 2 * lo, 0, -4 * lo, -46 * g); p.rot('jaw', 14 * lo)
            for i in range(b.nt): d = key(u - .018 * i, (0, 0), (hit * .62, 1), (hit * .80, 1.02), (hit * 1.12, -1.05), (hit * 1.35, -.9), (1, 0)); p.rot('tail%d' % (i + 1), (5 if i < 2 else -4) * lo, -(24 - 1.0 * i) * d)
            b.w.pose(p, {'fold': 1 - .55 * lo, 'half': .55 * lo}, flap=10 * lo); b.feet(p)
            if also: also(u, p, u * secs)
        b.clip(name, secs, f, False)
    def gale(b, name='wing_gust', secs=2.8, also=None, beats=((.34, .44), (.60, .70)), high=26):
        """up on the hind legs, the wings thrown wide and beaten forward, twice"""
        def f(u, p):
            k = b.h; g = key(u, (0, 0), (.06, -.12), (.24, 1), (.76, .92), (.88, 0), (1, 0)); l = bump(u, .84, .90, 1.0); B = 0.0; 
            for a, c in beats: B += key(u, (a - .12, 0), (a, 1), (c, -1), (c + .10, 0)) if a - .12 < u < c + .10 else 0
            p.move('hips', 0, .12 * k * g, -.07 * k * g - .06 * k * l - .02 * k * B); p.rot('hips', -high * g + 4 * l + 3 * B); p.rot('chest', -5 * g + 6 * l - 4 * B); b.necks(p, high * .35 * g - 6 * B, 10 * g + 6 * l, 6 * g, high * .22 * g + 6 * B); p.rot('jaw', 26 * max(g, 0)); b.tail_(p, u * 2, 6, -18 * g); m = max(0, g); up_ = max(B, 0); dn = max(-B, 0); b.w.pose(p, {'fold': max(0, 1 - m * 1.02), 'mantle': m * (1 - up_ - dn) + .02, 'half': m * up_, 'down': m * dn}, flap=26 * up_ - 6 * dn, sweep=(-22 * up_ + 46 * dn) * m); ht = rx(-high * max(g, 0)) @ V(0, -b.len * .8, 0) - V(0, -b.len * .8, 0); b.feet(p, {'fL': (0, ht[1] * .5 - .05 * k * m, max(0, ht[2] * 1.05), 55 * m), 'fR': (0, ht[1] * .5 - .13 * k * m, max(0, ht[2] * 1.12 - .04 * k * m), 45 * m)})
            if also: also(u, p, u * secs)
        b.clip(name, secs, f, False)
    def air(b, p, k=1.0):
        """the legs laid back, the neck stretched, as in flight"""
        p.rot('neck1', 20 * k); p.rot('neck2', 22 * k); p.rot('neck3', -8 * k); p.rot('head', -28 * k)
        for s in 'LR': p.rot('fUp' + s, 66 * k); p.rot('fLo' + s, -14 * k); p.rot('fFt' + s, 42 * k); p.rot('hUp' + s, 40 * k); p.rot('hLo' + s, 26 * k); p.rot('hFt' + s, 40 * k); p.rot('hTo' + s, 20 * k)
    def soar(b, name='fly', secs=1.6, beat=1.0, also=None, bank=0):
        def f(u, p):
            a = S(u); d = S(u, -.18); k = b.h; b.air(p); p.move('hips', 0, 0, -.055 * k * beat * S(u, -.02) + (.03 * k * S(u) if not beat else 0)); p.rot('hips', 3 * beat * S(u, .2)); p.rot('chest', -2 * beat * S(u, .2)); p.rot('neck1', -3 * beat * S(u, .1)); p.rot('head', 3 * beat * S(u, .05)); b.tail_(p, u, 4 if beat else 7, -8, .09, 1, 3 * beat); p.rot('jaw', 5)
            t = max(0, S(u, .02)) * beat; b.w.pose(p, {'spread': 1 - .42 * t, 'tuck': .42 * t + 1e-6}, flap=(6 + 34 * S(u, .25)) if beat else 9 + 2.5 * S(u), tip=-.45 * S(u, .02) if beat else 0)
            if also: also(u, p, u * secs)
        b.clip(name, secs, f)
    def roar(b, name='cast', secs=2.4, also=None):
        def f(u, p):
            g = key(u, (0, 0), (.18, -.5), (.36, 1), (.74, 1), (1, 0)); k = b.h; m = max(0, g); p.move('hips', 0, 0, -.05 * k * abs(g)); p.rot('hips', -5 * g); p.rot('chest', -6 * g); b.necks(p, -14 * g, -14 * g, -8 * g, -6 * g, 10 * S(u * 2) * m, 2 * S(u * 14) * m); p.rot('jaw', 42 * m); b.tail_(p, u * 2, 6, 14 * m); b.w.pose(p, {'fold': 1 - m, 'mantle': m}, flap=8 * m + 2 * S(u * 10) * m); p.rot('earL', 28 * m); p.rot('earR', 28 * m); b.feet(p)
            if also: also(u, p, u * secs)
        b.clip(name, secs, f, False)
    def wince(b, name='hit', secs=.8, also=None):
        def f(u, p): g = key(u, (0, 0), (.22, 1), (.5, .5), (1, 0)); k = b.h; p.move('hips', .02 * k * g, .05 * k * g, -.05 * k * g); p.rot('hips', 3 * g, 5 * g); p.rot('chest', 3 * g, -7 * g, 4 * g); b.necks(p, -12 * g, -10 * g, 10 * g, 12 * g, -40 * g, 12 * g); p.rot('jaw', 26 * g); b.tail_(p, u, 5, 16 * g); b.w.pose(p, {'fold': 1 - .5 * g, 'half': .5 * g}, flap=8 * g); b.feet(p); also and also(u, p, u * secs)
        b.clip(name, secs, f, False)
    def die(b, name='death', secs=3.4, also=None):
        """it rears once more, its fore legs give way, the neck falls along the ground, a wing spreads over it"""
        def f(u, p):
            k = b.h; r = bump(u, .0, .16, .36); a = key(u, (0, 0), (.20, 0), (.46, .8), (.52, .76), (.64, 1), (1, 1)); n = key(u, (0, 0), (.32, 0), (.66, 1.04), (.72, .97), (.78, 1), (1, 1)); drop = b.J['hips'][2] - .30 * k * b.th; p.move('hips', .10 * k * a, 0, -drop * a * .86 - .03 * k * r); p.rot('hips', -10 * r + 4 * bump(u, .25, .42, .64), 0, 14 * a); p.rot('spine', 0, 4 * a, 0); p.rot('chest', 2 * a - 6 * r, 8 * a, 4 * a); dn = math.degrees(math.atan2(b.J['head'][2] - b.J['neck1'][2], b.hd)) * 0; b.necks(p, -20 * r + 40 * n, -18 * r + 34 * n, 6 * r - 8 * n, 10 * r - 64 * n, 46 * n, 10 * n); p.rot('jaw', 34 * r + 12 * n); b.tail_(p, u, 5 * (1 - a), -6 * a); [p.rot('tail%d' % (i + 1), 0, 9 * a) for i in range(b.nt)]
            wv = max(0, 1 - a); b.w.pose(p, {'fold': wv * (1 - r) + .001, 'mantle': wv * r, 'tuck': a * .5, 'down': a * .5}, flap=-6 * a + 20 * r, only=1); b.w.pose(p, {'fold': wv * (1 - r) + a * .55, 'mantle': wv * r, 'half': a * .30 + .001, 'down': a * .15}, flap=-4 * a, only=-1); F = {}
            for l, (x, y) in {'fL': (.16, -.22), 'fR': (-.12, -.40), 'hL': (.22, -.10), 'hR': (-.04, .02)}.items(): F[l] = (x * k * a, y * k * a, 0, 10 * a if l[0] == 'h' else 0)
            b.feet(p, F); also and also(u, p, u * secs)
        b.clip(name, secs, f, False)
