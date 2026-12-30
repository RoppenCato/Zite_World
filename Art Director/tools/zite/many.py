"""Everything on many legs: spider (4 pairs), scorpion (4 pairs, claws, tail), scarab (3 pairs), crab (4 pairs, claws), a tree that walks on its roots. from zw import *; from rig import *; from many import *
    b = Many(h=.55, body=(.55, .46, .28), abdomen=(.80, .66, .60), pairs=4, reach=1.05, knee=.95, ...)      metres. The front looks to -y
         h the middle of the body over the ground; body (long, wide, high) the front body, its middle at the nought; abdomen the same for the hind body (None: there is none), lift: degrees its tip points up
         reach from hip to foot, one number or one for each pair (front first); knee how high the highest joint stands; fan (front, back): which way the first and the last pair point, degrees from straight aside (or one number for each pair)
         parts 3 or 4 bones a leg; prof: the leg's own line instead: [(part of the reach, part of the knee's height), ...], one for each joint after the hip, the last is (1, 0)
         claws=(long, aside): two arms with pincers, how long and how far from the middle;  tail=(long, bones): a tail that arches up and forward;  feelers=True two little arms at the mouth
    bones: root body head jawL abdomen rear (its tip)  legs l1aL l1bL l1cL (l1dL) .. l4cR (1 the front pair)  armaL armbL clawL nipL (the pincer's finger that moves)  tail1..n  feelL.  More by b.bone(..) / b.pair(..)
         b.J['l1aL'] where a joint lies;  b.line(1, 'L') all points of a leg, its foot last;  b.FEET all legs as (1, 'L') ..
    b.leg(1, 'L', r=.05, col='blue', joint='cyan', a=.2)      a leg of hard pieces, thick in the middle and thin at the joints: [(skin, bone), ...] to go on with; put in your parts:  parts += b.leg(..)
    b.pincer('L', col, size)                         a claw in two pieces: [(skin, bone), ...]
    MOVEMENTS (each may be bent: also=f(u, p, s) adds to it, before the feet are set):
    b.idle(secs=3.2)  b.walk(secs, stride)  b.run(secs, stride)      legs in two groups, one always on the ground; the speed printed is the one at which the feet do not slide; side=1 goes sideways (a crab)
    b.bite('attack')  b.rear('attack2')  b.call('cast')  b.spin('web')  b.pounce('leap')  b.flinch('hit')  b.fall('death')  b.pinch('attack')  b.sting('attack2')      each: name, secs=, hit= (which part of it the blow lands at)
    IN A POSE OF YOUR OWN: first the body (p.move('body', ..), p.rot('body', ..)), then, last of all,
    b.feet(p, {(1, 'L'): (x, y, z), ...}, curl=0)    where each foot is, from where it stands at rest (missing: it stands still, whatever the body does); curl 0..1: the legs drawn in over the belly
    reach_to(rig, p, bones, target, pole)            for any chain of bones (a root, a tentacle, a long arm): its tip brought to that place in the world, all joints sharing the bend as it is at rest, the hump toward pole. Call it when what it hangs on is posed
    where(rig, p)                                    (turn, place) of every bone in the pose as it is so far"""
from rig import *
def where(r, p, only=None):
    G, P = {}, {}
    for b in only or r.order: par, h = r.bones[b][0], r.head[b]; m = p.R.get(b, np.eye(3)); t = p.t.get(b, 0); G[b] = m if par is None else G[par] @ m; P[b] = h + t if par is None else P[par] + G[par] @ (h - r.head[par] + t)
    return G, P
def reach_to(r, p, chain, target, pole=(0, 0, 1), base=None):
    """the tip of the last bone of the chain at `target`; base: (turn, place) of the chain's parent if known"""
    par = r.bones[chain[0]][0]; Gp, Pp = base if base else [q[par] for q in where(r, p)]; H = Pp + Gp @ (r.head[chain[0]] - r.head[par] + p.t.get(chain[0], 0)); Q = np.array([r.head[b] for b in chain] + [r.tip[chain[-1]]]); D = np.diff(Q, axis=0); L = np.linalg.norm(D, axis=1); D = D / L[:, None]; c = getattr(r, '_bends', None)
    if c is None: c = r._bends = {}
    if tuple(chain) not in c:
        ax = sum(np.cross(D[i], D[i + 1]) for i in range(len(D) - 1)); ax = unit(ax) if np.linalg.norm(ax) > 1e-4 else unit(np.cross(np.asarray(pole, float), D[0])); c[tuple(chain)] = ax, np.concatenate([[0], np.cumsum([math.atan2(np.cross(D[i], D[i + 1]) @ ax, D[i] @ D[i + 1]) for i in range(len(D) - 1)])])
    ax, a = c[tuple(chain)]; a = a if np.abs(a).max() > .02 else np.arange(len(D)) * .02; want = np.asarray(target, float) - H; d = np.linalg.norm(want); end = lambda s: np.array([(L * np.cos(a * s)).sum(), (L * np.sin(a * s)).sum()]); lo, hi = 0.0, max(1.0, min(6.0, math.radians(285) / np.abs(a).max()))
    r.short = max(r.short, d - L.sum())
    for _ in range(22):
        m = (lo + hi) / 2
        if np.linalg.norm(end(m)) > d: lo = m
        else: hi = m
    s = (lo + hi) / 2; e = end(s); eps = math.atan2(e[1], e[0]); n = want / max(d, 1e-9); o = np.asarray(pole, float); o = o - n * (o @ n); o = unit(o) if np.linalg.norm(o) > 1e-5 else unit(np.cross(n, (1, .1, 0))); m = -o * (1 if eps >= 0 else -1); aw = np.cross(n, m); g = Gp
    for i, b in enumerate(chain): w = math.cos(a[i] * s - eps) * n + math.sin(a[i] * s - eps) * m; G = frame2(w, aw) @ frame2(D[i], ax).T; p.R[b] = g.T @ G; g = G
class Many(Rig):
    def __init__(b, h=.55, body=(.55, .46, .28), abdomen=(.80, .66, .60), pairs=4, reach=1.05, knee=.95, fan=(58, -62), parts=3, prof=None, lift=8, claws=None, tail=None, feelers=False, head=.22, jaw=.12, hips=.80):
        b.h, b.size, b.ab, b.pairs, b.parts_ = h, body, abdomen, pairs, parts; l, w, t = body; B = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, h), (0, -l * .30, h), min(w, t) * .45), 'head': ('body', (0, -l * .34, h + t * .05), (0, -l * .34 - head, h + t * .02), t * .4)}; b.knee = knee; super().__init__(B)
        y0 = -l * .34 - head * .85; b.pair('jaw', 'head', (w * .13, y0, h - t * .10), (w * .10, y0 - jaw * .35, h - t * .10 - jaw), w * .07)
        if abdomen: c, s = math.cos(math.radians(lift)), math.sin(math.radians(lift)); A = V(0, l * .42, h + t * .10); b.bone('abdomen', 'body', A, A + V(0, abdomen[0] * .75 * c, abdomen[0] * .75 * s), min(abdomen[1:]) * .42); T = A + V(0, abdomen[0] * .80 * c, abdomen[0] * .80 * s); b.bone('rear', 'abdomen', T, T + V(0, abdomen[0] * .2 * c, abdomen[0] * .2 * s), min(abdomen[1:]) * .2)
        if feelers: b.pair('feel', 'head', (w * .24, y0 + head * .25, h - t * .05), (w * .30, y0 - head * .75, h - t * .55), w * .06)
        R_ = np.broadcast_to(np.atleast_1d(np.asarray(reach, float)), (pairs,)) if np.ndim(reach) == 0 or len(np.atleast_1d(reach)) == 1 else np.asarray(reach, float); F_ = np.linspace(fan[0], fan[1], pairs) if len(fan) == 2 and pairs != 2 else np.asarray(fan, float); prof = prof or {3: [(.33, 1.0), (.74, .60), (1, 0)], 4: [(.22, .84), (.48, 1.0), (.80, .52), (1, 0)]}[parts]; parts = b.parts_ = len(prof); b.FEET = [(i + 1, s) for i in range(pairs) for s in 'LR']; b.stand = {}; b.out = {}
        for i in range(pairs):
            f = i / max(1, pairs - 1); H = V(w * .5 * hips * (1 - .22 * (2 * f - 1) ** 2), lerp(-l * .34, l * .36, f), h - t * .08); a = math.radians(F_[i]); d = V(math.cos(a), -math.sin(a), 0); P = [H] + [H * [1, 1, 0] + d * R_[i] * q + V(0, 0, z * knee) for q, z in prof]; up = 'body'
            for j in range(parts): n = 'l%d%s' % (i + 1, 'abcdef'[j]); b.pair(n, up, P[j], P[j + 1], .04); up = n
            for s, k in (('L', 1), ('R', -1)): b.stand[(i + 1, s)] = P[-1] * [k, 1, 1]; b.out[(i + 1, s)] = d * [k, 1, 1]
        b.armed = bool(claws); b.nt = tail[1] if tail else 0
        if claws: q, x = claws; S0 = V(w * .34, -l * .36, h - t * .05); E = V(x, S0[1] - q * .30, h + t * .30); W_ = V(x * .92, S0[1] - q * .62, h - t * .05); T = V(x * .62, S0[1] - q * 1.10, h - t * .10); b.pair('arma', 'body', S0, E, .05); b.pair('armb', 'arma', E, W_, .05); b.pair('claw', 'armb', W_, T, .09); b.pair('nip', 'claw', lerp(W_, T, .45) + V(-.02, 0, 0), T + V(-x * .10, 0, 0), .04)
        if tail:
            q, n = tail; up = 'rear' if abdomen else 'body'; P = b.tip[up].copy() if abdomen else V(0, l * .5, h + t * .1); a = 18.0
            for i in range(n): e = P + V(0, math.cos(math.radians(a)), math.sin(math.radians(a))) * q / n; b.bone('tail%d' % (i + 1), up, P, e, .06); up, P = 'tail%d' % (i + 1), e; a += 165.0 / n
        b.J = b.head
    # ---------------------------------------------------------------- flesh
    def legb(b, i, s): return ['l%d%s%s' % (i, 'abcdef'[j], s) for j in range(b.parts_)]
    def line(b, i, s): N = b.legb(i, s); return np.array([b.head[n] for n in N] + [b.tip[N[-1]]])
    def leg(b, i, s, r=.05, col='blue', joint=None, a=1.0, n=7, shape=None, tip='ink', jr=.80, seg=5, up=(0, 0, 1), last=None):
        """hard pieces along the leg; r how thick it is at its thickest; joint: a ball's colour at each joint (a: under 1 it shines); shape: how thick each piece is [(at its start, its middle, its end), ...], part of r; last: the last piece's colour"""
        P = b.line(i, s); m = len(P) - 1; shape = shape or [(.55, 1.0, .62), (.62, .80, .42), (.44, .50, .10), (.3, .3, .05)] if m == 3 else shape or [(.60, .85, .62), (.60, 1.0, .60), (.60, .72, .40), (.42, .46, .08)]; o = []; N = b.legb(i, s)
        for j in range(m):
            q = shape[j]; e = P[j + 1] - P[j]; k = pipe([P[j], lerp(P[j], P[j + 1], .35) + np.asarray(up, float) * np.linalg.norm(e) * .035, lerp(P[j], P[j + 1], .7) + np.asarray(up, float) * np.linalg.norm(e) * .02, P[j + 1]], np.array([q[0], q[1], lerp(q[1], q[2], .55), q[2]]) * r, n, seg, col if last is None or j < m - 1 else last, ends=('round', 'round' if j < m - 1 else 'tip'))
            if j == m - 1 and tip is not None: dye(k, tip, ss(.55, .95, np.linalg.norm(k.p - P[j], axis=1) / np.linalg.norm(e)))
            o.append((k, N[j]))
            if joint is not None and j: g = ball(P[j], r * jr * (shape[j][0] + shape[j - 1][2]) * .72, joint, n, 5); g.a[:] = a; o.append((g, N[j]))
        return o
    def pincer(b, s, col='red', size=1.0, tip=None, tris=420):
        """a claw: a swollen palm that ends in the fixed finger, and the finger that moves"""
        k = 1 if s == 'L' else -1; W_, T = b.head['clawL'], b.tip['clawL']; N, E = b.head['nipL'], b.tip['nipL']; d = T - W_; L = np.linalg.norm(d); r = L * .30 * size; lo, hi = np.minimum(W_, T) - r * 1.6, np.maximum(W_, T) + r * 1.6; f = Field(lo, hi, L / 26); f.ell(lerp(W_, T, .34), np.array([r, L * .34, r * .92]), r * .3, aim_(d)); f.chain([lerp(W_, T, .5) + V(r * .5, 0, 0), lerp(W_, T, .8) + V(r * .75, 0, 0), T + V(0, 0, 0)], [r * .55, r * .38, r * .08], r * .3); f.ell(W_, (r * .45,) * 3, r * .3); palm = blob(f, tris, col); m = lerp(N, E, .5) + V(-r * .35, 0, 0); nip = horn([N, m, E], r * .42, 7, tip or col, 5); o = [(palm, 'clawL'), (nip, 'nipL')]; return o if k > 0 else [(mirror(q), n[:-1] + 'R') for q, n in o]
    # ---------------------------------------------------------------- movements
    def feet(b, p, at_=None, curl=0.0, tuck=None):
        """call it last. curl: legs drawn in over the belly; tuck: the place they are drawn to (forward, in from the hip, under the belly), parts of h"""
        at_ = at_ or {}; G, P = where(b, p, ['root', 'body']); g, c = G['body'], P['body']; tuck = tuck or (.0, .55, .62)
        for l in b.FEET:
            t = b.stand[l] + np.asarray(at_.get(l, (0, 0, 0)), float)[:3]; o = b.out[l]; H = b.head['l%da%s' % l]
            if curl: q = c + g @ (H - b.head['body'] + V(-H[0] * tuck[1], o[1] * .16 * b.h + tuck[0] * b.h, -tuck[2] * b.h)); t = lerp(t, q, curl)
            reach_to(b, p, b.legb(*l), t, g @ (o * lerp(.25, .9, curl) + V(0, 0, lerp(1, .5, curl))), (g, c))
    def _go(b, name, secs, f, loop, also):
        def fn(u, p):
            F = f(u, p) or {}; c = F.pop('curl', 0) if isinstance(F, dict) else 0
            if also: also(u, p, u * secs)
            b.feet(p, F, c)
        b.clip(name, secs, fn, loop)
    def extras(b, p, u, nip=8, tail=5, jaw=5, turns=1):
        """what hangs on: jaws that work, pincers that open and shut, a tail that sways"""
        for s, k in (('L', 0), ('R', .37)):
            p.rot('jaw' + s, jaw * S(u * 2 * turns + k) - jaw * .5)
            if 'feelL' in b.bones: p.rot('feel' + s, 9 * S(u * 3 * turns + k), 0, 5 * S(u * 2 * turns + k))
            if b.armed: b.arm(p, s, nip=nip * max(0, S(u * 2 * turns + k)), up=3 * S(u * turns + k))
        for i in range(b.nt): p.rot('tail%d' % (i + 1), 2.0 * S(u * turns - .08 * i), tail * S(u * turns - .12 * i) / max(1, b.nt ** .5))
    def arm(b, p, s, up=0, fwd=0, nip=0, out=0, turn=0):
        """a claw's arm: up raised, fwd thrust forward (0..1), out spread, nip how wide its finger stands open; degrees"""
        k = 1 if s == 'L' else -1; p.rot('arma' + s, -up, k * (out - 26 * fwd)); p.rot('armb' + s, up * .3, -k * (out * .5 - 38 * fwd)); p.rot('claw' + s, up * .4, k * (-10 * fwd) - k * turn); p.rot('nip' + s, 0, -k * nip)
    def idle(b, name='idle', secs=3.2, also=None, breath=1.0, tap=((1, 'L', .12), (3, 'R', .62))):
        """breathes; now and then a leg is lifted and set down again (tap: which, when)"""
        def f(u, p):
            k = b.h; p.move('body', .02 * k * S(u, .1), 0, k * .035 * S(u) * breath); p.rot('body', 1.4 * S(u, .1) * breath, 2.0 * S(u, .3), .8 * S(u, .05)); p.rot('head', -1.5 * S(u, .1), 5 * S(u, .55))
            if b.ab: p.rot('abdomen', 3.0 * S(u, .2) * breath, 3 * S(u, .4)); p.rot('rear', 5 * S(u * 2, .1))
            b.extras(p, u); F = {}
            for i, s, t in tap:
                if i <= b.pairs: q = bump(u, t, t + .06, t + .12) + .8 * bump(u, t + .12, t + .17, t + .23); F[(i, s)] = b.out[(i, s)] * .10 * k * q + V(0, 0, .30 * k * q)
            return F
        b._go(name, secs, f, True, also)
    def gait(b, name, secs, stride, duty=.58, lift=.30, bob=.03, lag=.05, side=0, sway=3.0, low=0.0, lean=0.0, also=None, jaw=5):
        def f(u, p):
            k = b.h; F = {}
            for i, s in b.FEET:
                ph = (.5 if (i + (s == 'R')) % 2 else 0) + lag * (b.pairs - i); y, z, _ = step(u, ph % 1.0, stride, lift * k, duty); F[(i, s)] = (y, 0, z) if side else (0, -y, z)
            p.move('body', .02 * k * S(u, .1), 0, k * (bob * S(u * 2, .1) - low)); p.rot('body', lean + 1.2 * S(u * 2, .3), sway * S(u, .05), sway * .5 * S(u, .2)); p.rot('head', -lean * .6, -sway * .7 * S(u, .05))
            if b.ab: p.rot('abdomen', 2.5 * S(u * 2, .15) - lean * .4, -sway * 1.6 * S(u, -.08), 0); p.rot('rear', 3 * S(u * 2))
            b.extras(p, u, 5, 6, jaw); return F
        b._go(name, secs, f, True, also); print('    %s: %.2f m/s keeps the feet still' % (name, stride / (duty * secs)))
    def walk(b, name='walk', secs=.90, stride=None, **kw): b.gait(name, secs, stride or .34 * float(np.mean([abs(q[0]) for q in b.stand.values()])), **kw)
    def run(b, name='run', secs=.42, stride=None, **kw): b.gait(name, secs, stride or .52 * float(np.mean([abs(q[0]) for q in b.stand.values()])), **{**dict(duty=.46, lift=.42, bob=.05, sway=4.5, lean=4, low=.06), **kw})
    def bite(b, name='attack', secs=.87, also=None, reach=.8, hit=.46):
        """sinks back, the front legs open like a door, then the whole body snaps forward and the jaws shut"""
        def f(u, p):
            k = b.h; g = key(u, (0, 0), (hit * .62, 1), (hit * .82, .9), (hit, 0), (1, 0)); s = key(u, (0, 0), (hit * .80, 0), (hit, 1), (hit + .12, .92), (.95, 0), (1, 0)); p.move('body', 0, (.38 * g - reach * s) * k, (-.12 * g - .10 * s) * k); p.rot('body', -13 * g + 13 * s); p.rot('head', -10 * g + 8 * s)
            if b.ab: p.rot('abdomen', -8 * g + 14 * s); p.rot('rear', 8 * s)
            o = key(u, (0, 0), (hit * .6, 1), (hit * .93, 1), (hit + .02, -.15), (hit + .2, .1), (1, 0)); [p.rot('jaw' + x, -52 * o, 0, -y * 14 * o) for x, y in (('L', 1), ('R', -1))]
            if 'feelL' in b.bones: [p.rot('feel' + x, -40 * g + 10 * s, y * 22 * g) for x, y in (('L', 1), ('R', -1))]
            if b.armed: [b.arm(p, x, 30 * g, s - .3 * g, 25 * g, 25 * g) for x in 'LR']
            for i in range(b.nt): p.rot('tail%d' % (i + 1), 4 * g - 5 * s)
            q = bump(u, hit * .20, hit * .60, hit); return {**{(1, x): V(y * .35 * q, .05 * q - .75 * reach * s, .95 * q) * k for x, y in (('L', 1), ('R', -1))}, **{(2, x): (0, -.45 * reach * k * s, .25 * k * bump(u, hit * .7, hit * .85, hit)) for x in 'LR'}}
        b._go(name, secs, f, False, also)
    def rear(b, name='attack2', secs=1.13, also=None, hit=.55, high=30, reach=.55):
        """up on the hind legs, the front ones spread wide against the sky, and down with both"""
        def f(u, p):
            k = b.h; g = key(u, (0, 0), (.10, -.10), (hit * .62, 1), (hit * .84, 1.04), (hit, 0), (1, 0)); s = key(u, (0, 0), (hit * .86, 0), (hit, 1), (hit + .14, .85), (1, 0)); p.move('body', 0, (.22 * g - reach * s) * k, (.38 * g - .22 * s) * k); p.rot('body', -high * g + 9 * s); p.rot('head', high * .45 * g)
            if b.ab: p.rot('abdomen', high * .55 * g - 6 * s); p.rot('rear', 10 * g)
            [p.rot('jaw' + x, -40 * max(g, 0), 0, -y * 12 * max(g, 0)) for x, y in (('L', 1), ('R', -1))]
            if 'feelL' in b.bones: [p.rot('feel' + x, -35 * g, y * 20 * g) for x, y in (('L', 1), ('R', -1))]
            if b.armed: [b.arm(p, x, 45 * g - 10 * s, .8 * s, 30 * g, 28 * max(g, 0)) for x in 'LR']
            w = S(u * 5 / hit * .5) * .10 * max(g, 0); F = {}
            for x, y in (('L', 1), ('R', -1)): L1 = abs(b.stand[(1, x)][0]) / k; F[(1, x)] = V(y * (.30 * g - .28 * L1 * s), -.10 * g - .85 * reach * s - .5 * s, (2.15 + w) * max(g, 0)) * k; F[(2, x)] = V(y * .12 * g, (.0 * g - .5 * reach * s), (.95 - w) * max(g, 0)) * k
            return F
        b._go(name, secs, f, False, also)
    def call(b, name='cast', secs=1.6, also=None, up=.42):
        """tall on all its legs, the hind body lifted, the front feet draw signs in the air"""
        def f(u, p):
            k = b.h; g = key(u, (0, 0), (.10, -.25), (.32, 1), (.80, 1), (1, 0)); m = max(g, 0); p.move('body', 0, .06 * k * g, up * k * g); p.rot('body', -12 * g, 3 * S(u * 3) * m); p.rot('head', -6 * g)
            if b.ab: p.rot('abdomen', 34 * g + 4 * S(u * 9) * m, 5 * S(u * 6) * m); p.rot('rear', 14 * g)
            b.extras(p, u, 25 * m, 8, 14 * m, 3)
            if b.armed: [b.arm(p, x, 30 * m, 0, 12 * m) for x in 'LR']
            a = TAU * u * 3; return {(1, x): V((.22 * math.cos(a) - .15) * y, -.25 + .10 * math.cos(a), 1.45 + .28 * math.sin(a + (0 if y > 0 else 1.2))) * k * m for x, y in (('L', 1), ('R', -1))}
        b._go(name, secs, f, False, also)
    def spin(b, name='web', secs=1.4, also=None, hit=.62, over=84):
        """the hind body swung up over the head, held, and flung: the thread leaves its tip at `hit`"""
        def f(u, p):
            k = b.h; g = key(u, (0, 0), (hit * .55, .92), (hit * .85, .80), (hit, 1.18), (hit + .14, 1.0), (1, 0)); s = bump(u, hit * .88, hit, hit + .30); c = key(u, (0, 0), (hit * .5, 1), (.85, .8), (1, 0)); p.move('body', 0, (.10 * c + .22 * s) * k, (-.10 * c + .06 * s) * k); p.rot('body', 12 * c); p.rot('head', -14 * c)
            if b.ab: p.rot('abdomen', over * g, 5 * S(u * 7) * bump(u, 0, hit * .6, hit)); p.rot('rear', 24 * g + 16 * s)
            b.extras(p, u, 4, 3, 10); return {(1, x): V(y * .15, -.12, 0) * k * c for x, y in (('L', 1), ('R', -1))}
        b._go(name, secs, f, False, also)
    def pounce(b, name='leap', secs=.90, also=None, high=1.3):
        def f(u, p):
            k = b.h; g = key(u, (0, 0), (.24, 1), (.36, 0), (1, 0)); a = bump(u, .28, .52, .76); l = bump(u, .72, .80, 1.0); p.move('body', 0, .12 * k * g, k * (high * a - .34 * g - .30 * l)); p.rot('body', key(u, (0, 0), (.24, 6), (.42, -24), (.62, 4), (.78, 12), (1, 0)));
            if b.ab: p.rot('abdomen', -12 * g + 12 * a)
            [p.rot('jaw' + x, -45 * a) for x in 'LR']; b.extras(p, u, 4, 3, 0); return {l_: b.out[l_] * k * (.10 * a) + V(0, (-.35 if l_[0] <= b.pairs / 2 else .30) * a * k, high * .78 * a * k) for l_ in b.FEET}
        b._go(name, secs, f, False, also)
    def flinch(b, name='hit', secs=.47, also=None):
        def f(u, p):
            k = b.h; g = key(u, (0, 0), (.20, 1), (.5, .45), (1, 0)); p.move('body', .10 * k * g, .30 * k * g, -.20 * k * g); p.rot('body', -9 * g, 9 * g, 7 * g); p.rot('head', 12 * g, -9 * g); b.extras(p, u, 4, 3, 0); [p.rot('jaw' + x, -26 * g) for x in 'LR']
            if b.ab: p.rot('abdomen', 14 * g, -10 * g)
            if b.armed: [b.arm(p, x, 25 * g, 0, 20 * g, 20 * g) for x in 'LR']
            return {(1, 'L'): V(.05, .10, .55) * k * g, (2, 'R'): V(0, 0, .35) * k * g}
        b._go(name, secs, f, False, also)
    def fall(b, name='death', secs=1.7, also=None, side=1, rest=None):
        """staggers up, tips over onto its back; the legs curl in, twitch, and are still. rest: how high the body's middle lies at the end (reckoned)"""
        def f(u, p):
            k = b.h; g = key(u, (0, 0), (.16, 1), (.34, .2), (1, 0)); a = key(u, (0, 0), (.14, 0), (.40, 1), (.47, .94), (.54, 1), (1, 1)); p.move('body', side * .55 * k * a, .10 * k * g, k * (.30 * g + .75 * bump(u, .14, .28, .42))); p.rot('body', -16 * g - 6 * a, 0, 0); p.R['body'] = ry(side * 176 * a) @ p.R['body']; p.rot('head', -10 * g + 14 * a); [p.rot('jaw' + x, -34 * g - 16 * a) for x in 'LR']
            if b.ab: p.rot('abdomen', 10 * g - 6 * a)
            if b.armed: [b.arm(p, x, 30 * g - 25 * a, 0, 25 * g + 10 * a, 24 * g) for x in 'LR']
            for i in range(b.nt): p.rot('tail%d' % (i + 1), -26 * a / max(1, b.nt) * 3)
            c = key(u, (0, 0), (.18, 0), (.42, .55), (.70, .92), (.76, .82), (.82, .98), (1, 1)); return {'curl': c, **{l_: V(0, 0, .5 * k * g * (l_[0] < 3)) for l_ in b.FEET}}
        b._go(name, secs, f, False, also); b.ground(name, 'body', only=lambda u: u > .30)
    def pinch(b, name='attack', secs=.93, also=None, hit=.48, reach=.5):
        """both claws drawn back and open, then thrust forward and shut"""
        def f(u, p):
            k = b.h; g = key(u, (0, 0), (hit * .6, 1), (hit * .84, 1), (hit, 0), (1, 0)); s = key(u, (0, 0), (hit * .8, 0), (hit, 1), (hit + .14, .9), (1, 0)); p.move('body', 0, (.25 * g - reach * s) * k, (-.05 * g - .10 * s) * k); p.rot('body', -8 * g + 6 * s); [b.arm(p, x, 22 * g - 6 * s, s - .5 * g, 34 * g, key(u, (0, 0), (hit * .5, 38), (hit * .97, 38), (hit + .03, -6), (1, 0))) for x in 'LR']; [p.rot('jaw' + x, -20 * g) for x in 'LR']
            for i in range(b.nt): p.rot('tail%d' % (i + 1), 5 * g - 3 * s)
            return {(1, x): (0, -.35 * reach * k * s, .2 * k * bump(u, hit * .7, hit * .85, hit)) for x in 'LR'}
        b._go(name, secs, f, False, also)
    def sting(b, name='attack2', secs=1.1, also=None, hit=.55, reach=.35, whip=13):
        """the tail drawn far back, then over the head and down before it"""
        def f(u, p):
            k = b.h; g = key(u, (0, 0), (hit * .66, 1), (hit * .86, 1.05), (hit, 0), (1, 0)); s = key(u, (0, 0), (hit * .84, 0), (hit, 1), (hit + .10, 1), (1, 0)); p.move('body', 0, (.10 * g - reach * s) * k, (-.18 * g + .10 * s) * k); p.rot('body', 5 * g + 8 * s);
            if b.ab: p.rot('abdomen', -8 * g + 24 * s); p.rot('rear', 12 * s)
            for i in range(b.nt): p.rot('tail%d' % (i + 1), (-whip * 1.1 * g + whip * s * (1.7 if i < b.nt * .5 else -.35)) * (6 / b.nt))
            if b.armed: [b.arm(p, x, 14 * g, 0, 26 * g + 10 * s, 24 * g) for x in 'LR']
            return {}
        b._go(name, secs, f, False, also)
def aim_(d):
    """a turn for Field.ell that lays its y along d"""
    y = unit(d); x = unit(np.cross(y, (0, 0, 1))); return np.stack([x, y, np.cross(x, y)], 1)
