"""Everyone who goes on four legs: wolf, boar, stag, lion, shadow beast, dragon. from zw import *; from rig import *; from four import *
    b = Four(h=.80, long=.80, wide=.13, neck=(.26, .34), head=.24, tail=(.5, 4), leg=.62, hoof=False, thick=1)     metres: h the height of the back over the ground at the shoulder; long from shoulder to hip; wide half the distance between the feet;
         neck (forward, up) from the shoulders to the skull; head the length from skull to nose; tail (length, bones); leg how much of h is leg (elbow at that height);  rump how high the hip lies against h (1); knee how strongly the hind leg is bent (1)
    bones: root hips spine chest neck1 neck2 head jaw tail1..n earL earR; fore legs fUpL fLoL fFtL fToL (upper arm, forearm, pastern, paw), hind legs hUpL hLoL hFtL hToL (thigh, shin, hock to paw, paw); the same with R. More by b.bone(..) / b.pair(..): wings, mane, a tree on the back
         b.J['head'] where a joint lies
    b.flesh(tris, col, chest=1, belly=1, rump=1, neck=1, legs=1, muscle=1, more=fn(field, b))     trunk, neck and legs down to the pastern in one skin; the head is yours: b.snout(...) gives a beginning
    b.paw('fL', col, size, claws)  b.hooves('fL', col)
    MOVEMENTS (each may be bent: also=f(u, p, s) adds to it):
    b.idle(secs=3.2)  b.walk(secs, stride)  b.trot(..)  b.run(secs, stride)     run is a gallop; wolf .50 s, boar .42, stag .62, dragon .9.  The speed printed is the one at which the feet do not slide
    b.bite('attack')  b.claw('attack2')  b.pounce('leap')  b.ram('charge')  b.rear('attack2')  b.call('cast')  b.flinch('hit')  b.fall('death')  b.hop('jump')     each: name, secs=
    b.feet(p, {'fL': (x, y, z, pitch), ...})     in a pose of your own: where each paw is, from where it stands at rest (missing: it stands)"""
from rig import *
LEGS = ('fL', 'fR', 'hL', 'hR')
class Four(Rig):
    def __init__(b, h=.80, long=.80, wide=.13, neck=(.26, .34), head=.24, tail=(.5, 4), leg=.62, rump=1.0, knee=1.0, hoof=False, thick=1.0, ear=.12):
        b.h, b.len, b.wide, b.hoof, b.th = h, long, wide, hoof, thick; hd, tl = head, tail; L = long; yf, yh = -L * .5, L * .5; T = thick * h; g = .035 * h if not hoof else .02 * h; r = lambda k: k * T; z0 = h * leg; bz = h * .86; B = {}
        B['root'] = (None, (0, 0, 0)); B['hips'] = ('root', (0, yh * .80, bz * rump), (0, yh * 1.10, bz * rump * .97), r(.17)); B['spine'] = ('hips', (0, yh * .45, bz * (rump + 1) / 2), (0, yf * .15, bz * .99), r(.18)); B['chest'] = ('spine', (0, yf * .15, bz * .99), (0, yf * .95, bz * .95), r(.19))
        n0 = V(0, yf * .98, bz * 1.02); n2 = n0 + V(0, -neck[0], neck[1]); n1 = lerp(n0, n2, .5) + V(0, -.04 * h * 0, .02 * h); B['neck1'] = ('chest', n0, n1, r(.13)); B['neck2'] = ('neck1', n1, n2, r(.11)); B['head'] = ('neck2', n2, n2 + V(0, -hd, -.10 * hd), hd * .36); B['jaw'] = ('head', n2 + V(0, -hd * .20, -hd * .26), n2 + V(0, -hd * .95, -hd * .34), hd * .12)
        t = V(0, yh * 1.12, bz * rump * 1.0); p = 'hips'
        for i in range(tl[1]): q = t + V(0, tl[0] / tl[1] * .90, -tl[0] / tl[1] * .42); B['tail%d' % (i + 1)] = (p, t, q, r(.05)); p, t = 'tail%d' % (i + 1), q
        super().__init__(B); b.pair('ear', 'head', n2 + V(hd * .24, hd * .06, hd * .26), n2 + V(hd * .34, hd * .10, hd * .26 + ear), hd * .07); w = wide
        fl = z0      # fore: shoulder, elbow, wrist, toe
        b.pair('fUp', 'chest', (w * .92, yf * .72, bz * .80), (w, yf * .52, fl * .86), r(.075)); b.pair('fLo', 'fUp', (w, yf * .52, fl * .86), (w, yf * .66, h * .17), r(.048)); b.pair('fFt', 'fLo', (w, yf * .66, h * .17), (w, yf * .74, g), r(.036)); b.pair('fTo', 'fFt', (w, yf * .74, g), (w, yf * .74 - .09 * h, g * .7), r(.034)); k = knee
        b.pair('hUp', 'hips', (w * .86, yh * .84, bz * rump * .88), (w * 1.02, yh * .84 - .16 * h * k, h * .46 * rump), r(.095)); b.pair('hLo', 'hUp', (w * 1.02, yh * .84 - .16 * h * k, h * .46 * rump), (w, yh * .84 + .13 * h * k, h * .25), r(.050)); b.pair('hFt', 'hLo', (w, yh * .84 + .13 * h * k, h * .25), (w, yh * .84 + .05 * h * k, g), r(.036)); b.pair('hTo', 'hFt', (w, yh * .84 + .05 * h * k, g), (w, yh * .84 + .05 * h * k - .09 * h, g * .7), r(.034))
        b.J = b.head; b.nt = tl[1]; b.hd = hd; b.toe = {l: b.head[l[0] + 'To' + l[1]] for l in LEGS}
    # ---------------------------------------------------------------- flesh
    def flesh(b, tris=2600, col='fur', chest=1.0, belly=1.0, rump=1.0, neck=1.0, legs=1.0, muscle=1.0, vox=None, more=None, soft=1.0, tail=0.0):
        J, T = b.J, b.h * b.th; P = np.array(list(J.values())); lo, hi = P.min(0) - .30 * T, P.max(0) + .34 * T; lo[2] = -.03 * b.h; f = Field(lo, hi, vox or .0165 * b.h); k = .07 * T * soft; w = b.wide / b.h / .165
        f.ell(J['chest'] + V(0, -.17 * b.len, -.10 * b.h), np.array([.175 * w * chest, .24 * b.len / b.h * 1.0, .225 * chest]) * [T, b.h, T]); f.ell(J['spine'] + V(0, -.12 * b.len, -.06 * b.h), np.array([.155 * w * belly, .30 * b.len / b.h, .175 * belly]) * [T, b.h, T], k); f.ell(J['hips'] + V(0, .03 * b.len, -.06 * b.h), np.array([.155 * w * rump, .19 * b.len / b.h, .185 * rump]) * [T, b.h, T], k)
        N = [J['chest'] + V(0, -.26 * b.len, -.03 * b.h), J['neck1'], J['neck2'], J['head'] + V(0, .01, -.02 * b.h)]; f.chain(N, [q * T * neck for q in (.175, .150, .118, .098)], k)
        for x in 'LR':
            s = 1 if x == 'L' else -1; a, e, c, t = (J[n + x] for n in ('fUp', 'fLo', 'fFt', 'fTo')); f.ell(a + V(.0, .02 * b.h, -.02 * b.h), np.array([.070, .100, .130]) * T * muscle, k * .7); f.chain([a, e, lerp(e, c, .35) + V(0, .004, 0), c, lerp(c, t, .75)], [q * T * legs for q in (.075, .058, .050, .037, .040)], k * .5)
            a, e, c, t = (J[n + x] for n in ('hUp', 'hLo', 'hFt', 'hTo')); f.ell(lerp(a, e, .30) + V(0, .02 * b.h, 0), np.array([.082, .135, .150]) * T * muscle, k * .7); f.chain([a, e, lerp(e, c, .30) + V(0, .018 * b.h, 0), c, lerp(c, t, .80)], [q * T * legs for q in (.095, .062, .055, .036, .040)], k * .5)
        if tail: Q = [J['tail%d' % (i + 1)] for i in range(b.nt)] + [b.tip['tail%d' % b.nt]]; f.chain(Q, [tail * T * (1 - .85 * i / b.nt) for i in range(b.nt + 1)], k * .6)
        if more: more(f, b)
        return blob(f, tris, col, 1)
    def paw(b, l, col='fur', size=1.0, claws=None, tris=220, toes=3):
        T = b.h * b.th * size; t = b.toe[l]; s = 1 if l[1] == 'L' else -1; z = -t[2]; f = Field(t - V(.14, .20, .10) * T, t + V(.14, .12, .16) * T, .0095 * T); f.ell(t + V(0, .01 * T, z + .040 * T), np.array([.050, .058, .044]) * T); C_ = []
        for i in range(toes): u = i / max(1, toes - 1) - .5; q = t + V(u * .078 * T, (-.070 + .022 * abs(u)) * T, z + .026 * T); f.ell(q, np.array([.024, .040, .028]) * T * (3 / toes) ** .5, .010 * T); C_.append(q)
        f.halve(2, 0, 1); o = [blob(f, tris, col)]
        if claws: o += [horn([q + V(0, -.028, .004) * T, q + V(0, -.052, .002) * T, q + V(0, -.074, -.020) * T], .013 * T, 5, claws, 3) for q in C_]
        return fuse(o)
    def hooves(b, l, col='darkwood', size=1.0): T = b.h * b.th * size; t = b.toe[l] * [1, 1, 0]; return fuse([at(turn([(.050, 0), (.046, .030), (.036, .066)], 9, col, (.52, .95)), t + V(x * .022 * T, -.004 * T, 0), (-8, 0, 0), T) for x in (1, -1)])
    def snout(b, f=None, wide=1.0, nose=.55, high=1.0, chin=1.0, vox=.030):
        """a beast's head as a field to go on with: skull, cheeks, a muzzle to the nose's tip; nose: how broad the muzzle is at its end"""
        H, d = b.J['head'], b.hd; f = f or Field(H - np.array([.9, 1.35, .9]) * d, H + np.array([.9, .7, 1.0]) * d, vox * d); f.ell(H + V(0, -.12, .03) * d, np.array([.36 * wide, .40, .35 * high]) * d, .1 * d); [f.ell(H + V(.17 * x * wide, -.20, -.07) * d, np.array([.20, .24, .20]) * d, .1 * d) for x in (1, -1)]; f.chain([H + V(0, -.30, -.04) * d, H + V(0, -.70, -.12) * d, H + V(0, -.98, -.13) * d], [.24 * d, (.24 + nose * .20) / 2 * d, .22 * nose * d], .10 * d); f.chain([H + V(0, -.30, -.20) * d, H + V(0, -.62, -.26) * d, H + V(0, -.86, -.26) * d], [.14 * d * chin, .11 * d * chin, .075 * d * chin], .06 * d); return f
    # ---------------------------------------------------------------- movements
    def feet(b, p, at_=None):
        at_ = at_ or {}
        for l in LEGS:
            a, s = l; F = at_.get(l, (0, 0, 0, 0)); x, y, z, q = (*F, 0, 0, 0, 0)[:4]; toe, an = b.toe[l], b.head[a + 'Ft' + s]; T = toe + V(x, y, z); M = rx(q); p.foot((a + 'Up' + s, a + 'Lo' + s, a + 'Ft' + s), T + M @ (an - toe), q, 0, 0, (0, 1, 0) if a == 'f' else (0, -1, 0)); p.rot(a + 'To' + s, -q * .9 if q > 0 else -q * .5)
    def tail_(b, p, u, yaw=8, up=0, lag=.10, turns=1, pitch=0, base=None):
        N = ['tail%d' % (i + 1) for i in range(b.nt)]
        for i, n in enumerate(N): p.rot(n, -up / max(1, b.nt) + pitch * S(u * turns - lag * i), yaw * S(u * turns - lag * i - .1))
    def _go(b, name, secs, f, loop, also): b.clip(name, secs, (lambda u, p: (f(u, p), also(u, p, u * secs)) if also else f(u, p)), loop)
    def idle(b, name='idle', secs=3.2, also=None, low=0.0, breath=1.0):
        def f(u, p): k = b.h; p.move('hips', 0, 0, k * (-.006 * S(u) * breath - low)); p.rot('hips', .4 * S(u)); p.rot('chest', -1.2 * S(u + .05) * breath); p.rot('neck1', 2 * S(u + .1), 5 * S(u, .3)); p.rot('neck2', -1.5 * S(u + .12), 4 * S(u, .22)); p.rot('head', 1.5 * S(u * 2 + .2), 4 * S(u, .18), 2 * S(u, .1)); p.rot('jaw', 1.5 + 1.5 * S(u * 2)); b.tail_(p, u, 7); e = bump(u, .55, .59, .66) * 22; p.rot('earL', e); p.rot('earR', bump(u, .20, .24, .31) * 22); b.feet(p)
        b._go(name, secs, f, True, also)
    def gait(b, name, secs, stride, ph, duty, lift, bob=.02, beat=2, sway=2.0, nod=4, also=None, head=0, tail=10, tup=0, low=0.0):
        def f(u, p):
            k = b.h; F = {}
            for l in LEGS: y, z, q = step(u, ph[l], stride, lift * k, duty); F[l] = (0, -y, z, q * (.8 if not b.hoof else 1.1))
            p.move('hips', .008 * k * S(u, .1), 0, k * (bob * S(u * beat, .1) - low)); p.rot('hips', 1.0 * S(u * beat, .2), sway * S(u), sway * .5 * S(u, .1)); p.rot('spine', 0, -sway * S(u)); p.rot('chest', -1.2 * S(u * beat, .3), -sway * .6 * S(u), -sway * .6 * S(u)); p.rot('neck1', nod * S(u * beat, .15) + head, sway * .4 * S(u)); p.rot('neck2', -nod * .5 * S(u * beat, .05)); p.rot('head', -nod * .4 * S(u * beat, .0) - head * .8, sway * .3 * S(u)); p.rot('jaw', 3); b.tail_(p, u, tail, tup); p.rot('earL', 6 * S(u * beat, .4)); p.rot('earR', 6 * S(u * beat, .4)); b.feet(p, F)
        b._go(name, secs, f, True, also); print('    %s: %.2f m/s keeps the feet still' % (name, stride / (duty * secs)))
    def walk(b, name='walk', secs=1.0, stride=None, **kw): b.gait(name, secs, stride or .62 * b.h, {'hL': 0, 'fL': .25, 'hR': .5, 'fR': .75}, .62, kw.pop('lift', .11), .012, 2, 2.5, 3, **kw)
    def trot(b, name='trot', secs=.62, stride=None, **kw): b.gait(name, secs, stride or .66 * b.h, {'hL': 0, 'fR': .0, 'hR': .5, 'fL': .5}, .46, kw.pop('lift', .16), .030, 2, 1.5, 3, **kw)
    def run(b, name='run', secs=.50, stride=None, also=None, up=.10, arch=16, head=0, tup=30, low=.0, lift=.20):
        """a gallop: hind legs under, a push, fore legs out, all gathered in the air"""
        st = stride or .95 * b.h; ph = {'hL': .02, 'hR': .12, 'fL': .46, 'fR': .58}; duty = .30
        def f(u, p):
            k = b.h; F = {}
            for l in LEGS: y, z, q = step(u, ph[l], st, lift * k, duty, 45, -25); F[l] = (0, -y - (.05 * k if l[0] == 'f' else 0), z, q * (.9 if not b.hoof else 1.1))
            a = S(u, -.12); p.move('hips', 0, 0, k * (up * (.5 + .5 * S(u, -.02 + .55)) - .02 - low)); p.rot('hips', 9 * S(u, .30) - arch * .35 * a); p.rot('spine', arch * .55 * a); p.rot('chest', arch * .55 * a - 5 * S(u, .30)); p.rot('neck1', -arch * .5 * a + 5 * S(u, .1) + head + 8); p.rot('neck2', 5 * S(u, .02) + 4); p.rot('head', -6 * S(u, 0) - head * .8 - 8); p.rot('jaw', 8 + 5 * S(u)); b.tail_(p, u, 5, tup, .08, 1, 12); p.rot('earL', 28 + 8 * S(u)); p.rot('earR', 28 + 8 * S(u)); b.feet(p, F)
        b._go(name, secs, f, True, also); print('    %s: %.2f m/s keeps the feet still' % (name, st / (duty * secs)))
    def bite(b, name='attack', secs=.87, also=None, reach=.30, hit=.45):
        """crouches back, snaps forward; the blow lands at `hit`"""
        def f(u, p): k = b.h; g = key(u, (0, 0), (hit * .55, 1), (hit * .8, .2), (1, 0)); s = key(u, (0, 0), (hit * .6, -.25), (hit, 1), (hit + .12, .95), (1, 0)); p.move('hips', 0, -s * reach * k, -g * .10 * k - s * .02 * k); p.rot('hips', 6 * s); p.rot('chest', 8 * g + 2 * s); p.rot('neck1', -18 * g + 26 * s); p.rot('neck2', -14 * g + 8 * s); p.rot('head', 12 * g - 14 * s, 0, 14 * bump(u, hit * .8, hit + .08, hit + .3)); p.rot('jaw', 34 * key(u, (0, 0), (hit * .55, .5), (hit * .9, 1), (hit + .03, .02), (1, 0))); p.rot('earL', 30 * (g + max(s, 0))); p.rot('earR', 30 * (g + max(s, 0))); b.tail_(p, u, 9, 25 * g + 10); q = max(s, 0) * reach * k * .8; b.feet(p, {'fL': (0, -q, bump(u, hit * .6, hit * .8, hit) * .12 * k, 0), 'fR': (0, -q * .55, 0, 14 * max(s, 0)), 'hL': (0, 0, 0, 22 * max(s, 0)), 'hR': (0, 0, 0, 30 * max(s, 0))})
        b._go(name, secs, f, False, also)
    def claw(b, name='attack2', secs=1.0, also=None, side='R', hit=.5):
        """one paw lifted high and drawn across"""
        def f(u, p):
            k = b.h; g = key(u, (0, 0), (hit * .62, 1), (hit * .85, .9), (hit, 0), (1, 0)); s = key(u, (0, 0), (hit * .7, 0), (hit, 1), (hit + .15, .9), (1, 0)); x = 1 if side == 'L' else -1; o = 'L' if side == 'R' else 'R'; p.move('hips', -x * .05 * k * (g + s), -.12 * k * s, .03 * k * g - .06 * k * s); p.rot('hips', -10 * g + 5 * s); p.rot('chest', -8 * g + 6 * s, 14 * x * g - 16 * x * s, -10 * x * g + 8 * x * s); p.rot('neck1', 4 * g + 4 * s, -8 * x * g + 10 * x * s); p.rot('head', 8 * g, 6 * x * s); p.rot('jaw', 22 * max(g, s)); b.tail_(p, u, 10, 20)
            q = np.array([x * .30, -.35, .85]) * g + np.array([-x * .55, -.55, .10]) * s; b.feet(p, {'f' + side: (*(q * k), 50 * g + 10 * s), 'hL': (0, 0, 0, 10 * s), 'hR': (0, 0, 0, 10 * s)})
        b._go(name, secs, f, False, also)
    def pounce(b, name='leap', secs=.90, also=None, high=.55):
        """crouch, spring, land; the game moves it forward"""
        def f(u, p):
            k = b.h; g = key(u, (0, 0), (.24, 1), (.36, 0), (1, 0)); a = bump(u, .30, .52, .78); l = bump(u, .74, .82, 1.0); p.move('hips', 0, .08 * k * g, k * (high * a - .20 * g - .14 * l)); t = key(u, (.0, 0), (.24, 0), (.42, -26), (.62, 6), (.78, 14), (1, 0)); p.rot('hips', t); p.rot('chest', 6 * g + 8 * l); p.rot('neck1', -12 * g - t * .5); p.rot('head', 8 * g - 10 * a); p.rot('jaw', 30 * a); b.tail_(p, u, 5, 40 * a + 10); p.rot('earL', 35 * (g + a)); p.rot('earR', 35 * (g + a)); air = high * a * k
            b.feet(p, {'fL': (0, -.42 * k * a, air * 1.25, -20 * a), 'fR': (0, -.34 * k * a, air * 1.2, -20 * a), 'hL': (0, .42 * k * bump(u, .30, .46, .68), air * .9, 50 * bump(u, .24, .42, .70)), 'hR': (0, .36 * k * bump(u, .30, .46, .68), air * .9, 50 * bump(u, .24, .42, .70))})
        b._go(name, secs, f, False, also)
    def ram(b, name='charge', secs=.42, stride=None, also=None): b.run(name, secs, stride or .85 * b.h, lambda u, p, s: (p.rot('neck1', 20), p.rot('neck2', 14), p.rot('head', 16), also and also(u, p, s)), .06, 10)
    def rear(b, name='attack2', secs=1.4, also=None, hit=.60, high=40):
        """up on the hind legs, and down with both"""
        def f(u, p): k = b.h; g = key(u, (0, 0), (.12, -.10), (hit * .72, 1), (hit * .84, .95), (hit, 0), (1, 0)); s = bump(u, hit * .9, hit + .04, 1.0); L = (b.toe['hL'][1] - b.J['hips'][1]); p.move('hips', 0, .16 * k * g, -.05 * k * g - .10 * k * s); p.rot('hips', -high * g + 5 * s); p.rot('chest', -8 * g + 8 * s); p.rot('neck1', high * .4 * g + 14 * s); p.rot('head', high * .35 * g); p.rot('jaw', 25 * g); b.tail_(p, u, 6, 20 * g); y = b.J['chest'] - b.J['hips']; q = rx(-high * max(g, 0)) @ np.array([0, -b.len * .8, 0]) - np.array([0, -b.len * .8, 0]); w = 8 * S(u * 3) * g; b.feet(p, {'fL': (0, q[1] * .6 - .10 * k * g, max(0, q[2] * 1.05 + .05 * k * g * S(u * 3)), 60 * max(g, 0)), 'fR': (0, q[1] * .6 - .22 * k * g, max(0, q[2] * 1.15 - .05 * k * g * S(u * 3)), 50 * max(g, 0))})
        b._go(name, secs, f, False, also)
    def call(b, name='cast', secs=1.6, also=None, up=1.0):
        """the head thrown back: a howl, a roar"""
        def f(u, p): g = key(u, (0, 0), (.22, -.35), (.45, 1), (.78, 1), (1, 0)); p.move('hips', 0, 0, -.04 * b.h * abs(g)); p.rot('hips', -5 * g * up); p.rot('chest', -5 * g * up); p.rot('neck1', -26 * g * up); p.rot('neck2', -18 * g * up); p.rot('head', -14 * g * up, 0, 2 * S(u * 9) * max(g, 0)); p.rot('jaw', 32 * max(g, 0)); p.rot('earL', 35 * max(g, 0)); p.rot('earR', 35 * max(g, 0)); b.tail_(p, u, 4, 10); b.feet(p)
        b._go(name, secs, f, False, also)
    def flinch(b, name='hit', secs=.47, also=None):
        def f(u, p): g = key(u, (0, 0), (.22, 1), (.5, .5), (1, 0)); k = b.h; p.move('hips', .02 * k * g, .07 * k * g, -.07 * k * g); p.rot('hips', 4 * g, 6 * g); p.rot('chest', 5 * g, -10 * g, 6 * g); p.rot('neck1', -16 * g, -16 * g); p.rot('head', 14 * g, -10 * g, 14 * g); p.rot('jaw', 24 * g); p.rot('earL', 40 * g); p.rot('earR', 40 * g); b.tail_(p, u, 6, -30 * g); b.feet(p)
        b._go(name, secs, f, False, also)
    def fall(b, name='death', secs=1.5, also=None, side=1):
        """the legs give way, it falls on its side and lies"""
        def f(u, p):
            k = b.h; a = key(u, (0, 0), (.25, .25), (.55, 1), (.62, .97), (.70, 1), (1, 1)); g = key(u, (0, 0), (.16, 1), (.45, 0), (1, 0)); p.move('hips', side * .25 * k * a, 0, -.10 * k * g); p.R['root'] = np.eye(3); p.rot('hips', -6 * g); M = ry(side * 84 * a); p.R['hips'] = M @ p.R.get('hips', np.eye(3)); p.move('hips', 0, 0, -(b.J['hips'][2] - .16 * k * b.th) * a); p.rot('spine', 0, 6 * a); p.rot('chest', 0, 6 * a); p.rot('neck1', -20 * g + 16 * a, 10 * a); p.rot('neck2', 6 * a, 6 * a); p.rot('head', 8 * a, 4 * a); p.rot('jaw', 20 * g + 14 * a); b.tail_(p, u, 3, -20 * a); p.rot('earL', 20 * a); p.rot('earR', 20 * a)
            for i, l in enumerate(LEGS): q = (1, .72, .85, 1.1)[i]; w = 5 * S(u * 2.5 + i * .2) * bump(u, .3, .55, .95); p.rot(l[0] + 'Up' + l[1], (-26 if l[0] == 'f' else 22) * a * q + w); p.rot(l[0] + 'Lo' + l[1], (28 if l[0] == 'f' else -20) * a * q + 18 * g); p.rot(l[0] + 'Ft' + l[1], (30 if l[0] == 'f' else 24) * a * q)
        b._go(name, secs, f, False, also); b.ground(name, 'hips')
    def hop(b, name='jump', secs=.9, also=None, high=.6): b.pounce(name, secs, also, high)
