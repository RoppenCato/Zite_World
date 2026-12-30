"""Everyone who stands on two legs: the hero's own bones in other lengths, his movements lent and bent to another nature, and flesh to begin with. from zw import *; from rig import *; from man import *
    m = Man(S=.72, leg=.85, torso=1, arm=1.15, shoulder=.9, hip=1, neck=.8, head=1.5, thick=1.1)     S the whole size; the others against a man of 1.8 m. The bones: Hips Spine Spine1 Spine2 Neck Head, Left/Right + Shoulder Arm ForeArm Hand UpLeg Leg Foot ToeBase
         m.J['LeftHand'] where a joint lies (z up, front -y, arms straight out to the sides, palms down); m.k how large his step is against a man's
    m.bone('jaw', 'Head', (x, y, z), (x, y, z), r)      more bones: jaw, tail1.., earL, cape. Give them BEFORE lending; `also` moves them
    LENT: m.lend('walk')                                a movement of the hero's by the same name;  m.lend('attack', 'cut')  under another;  m.lend('attack2', 'chop', slow=1.3, cut=(.4, 1.9))  slower, only a part of it (seconds of the source)
        crouch=.06 (metres the hips sink, the knees bend)  wide=.04 (each foot further out)  out=12 (arms held off the body, degrees, for a fat or furry one)  lean={'Spine1': 14, 'Neck': -10} (bent forward, a hunch; or (pitch, yaw, roll))  also=f(u, p, s) (whatever else: tail, jaw, ears; s = seconds)
        less=.5 only half as far moved as he did;  loop=None: as it was;  mirror=True left for right
        Defaults for all his movements: m.nature = dict(crouch=.06, lean={...}, out=8)
    m.has()  the names that can be lent.   Your own: m.clip(name, secs, f) as in rig.py; m.stand(p, ...) begins from the lent 'idle' or 'ready' pose at a moment
    m.flesh(tris, col, chest=1, belly=1, hips=1, arms=1, fore=1, legs=1, calf=1, muscle=1, hunch=0)     the body from neck to ankles in one soft skin (without head, hands, feet)
    m.hand('Left', col, fist=True, fingers=3, size=1, claws=None)   m.foot('Left', col, size=1, toes=3, claws=None)
    m.hold(skin, 'Right')            a weapon made as weapons are (grip at the nought, z its length, +x its edge) laid into the fist:  m.add('body', ...) with solid(…, 'RightHand')
    m.wear(skin, tau=..)             weights for flesh and clothes;  legs stay with their own side
The file: r.save(path). One mesh 'body' is best. A head is m.solid(head, 'Head')."""
from rig import *
_L = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lend', 'man.npz')); _LN = [str(n) for n in _L['names']]; _C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
_X = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lend', 'more.npz'); _M = np.load(_X) if os.path.exists(_X) else {}
SRC = dict(zip(_LN, _L['at'])); AX = {n: _C @ a for n, a in zip(_LN, _L['axes'])}
LOOPING = 'idle idle_look walk jog run sneak sneak_walk swim tread carry row lie block sit sit_ground sleep tend ready guard mine ready_1h ready_2h ready_staff ready_wand charge_run spin_loop leap_air cast_loop_1h cast_loop_staff channel_loop ride_idle ride_run talk talk2 work stir sweep cheer float_idle float_go hold'.split()
PAR = {'Hips': None, 'Spine': 'Hips', 'Spine1': 'Spine', 'Spine2': 'Spine1', 'Neck': 'Spine2', 'Head': 'Neck'}
for _s in ('Left', 'Right'): PAR.update({_s + 'Shoulder': 'Spine2', _s + 'Arm': _s + 'Shoulder', _s + 'ForeArm': _s + 'Arm', _s + 'Hand': _s + 'ForeArm', _s + 'UpLeg': 'Hips', _s + 'Leg': _s + 'UpLeg', _s + 'Foot': _s + 'Leg', _s + 'ToeBase': _s + 'Foot'})
WIDE = {'Hips': .13, 'Spine': .125, 'Spine1': .13, 'Spine2': .13, 'Neck': .055, 'Head': .10, 'Shoulder': .062, 'Arm': .050, 'ForeArm': .040, 'Hand': .036, 'UpLeg': .080, 'Leg': .050, 'Foot': .038, 'ToeBase': .028}
def rots(q): x, y, z, w = np.moveaxis(q / np.linalg.norm(q, axis=-1, keepdims=True), -1, 0); return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1).reshape(q.shape[:-1] + (3, 3))
def _get(n, k):
    for q in (_M, _L):
        if k + n in q: return q[k + n]
    raise KeyError('no movement %s to lend; there are: %s' % (n, ' '.join(names())))
def names(): return sorted({k[2:] for q in (_L, _M) for k in q if k.startswith('q_')})
class Man(Rig):
    def __init__(m, S=1.0, leg=1.0, torso=1.0, arm=1.0, fore=None, shoulder=1.0, hip=1.0, neck=1.0, head=1.0, thick=1.0, hand=1.0):
        m.S, m.thick, m.hs, m.big = S, thick, head, hand; J = {}; hz = .083 + (.955 - .083) * leg; fore = fore or arm
        for n, p in SRC.items():
            x, y, z = p; b = n.replace('Left', '').replace('Right', ''); sd = side_(n)
            if b in ('UpLeg', 'Leg', 'Foot', 'ToeBase'): z = .083 + (z - .083) * leg if z > .083 else z; x = x + sd * .098 * (hip - 1)
            elif b == 'Hips': z = hz
            elif b in ('Spine', 'Spine1', 'Spine2'): z = hz + (z - .955) * torso
            elif b in ('Neck', 'Head'): z = hz + (1.50 - .955) * torso + (z - 1.50) * neck
            else:
                z = hz + (z - .955) * torso; x = {'Shoulder': .035 * shoulder, 'Arm': .192 * shoulder, 'ForeArm': .192 * shoulder + .282 * arm, 'Hand': .192 * shoulder + .282 * arm + .254 * fore}[b] * sd
            J[n] = np.array([x, y, z]) * S
        m.J = J; m.k = S * leg; tip = {'Hips': 'Spine', 'Spine': 'Spine1', 'Spine1': 'Spine2', 'Spine2': 'Neck', 'Neck': 'Head'}; B = {}
        for n in PAR:
            b = n.replace('Left', '').replace('Right', ''); s = n[:len(n) - len(b)]; sd = side_(n)
            t = J[tip[n]] if n in tip else J['Head'] + np.array([0, 0, .27]) * S * head if n == 'Head' else J[s + {'Shoulder': 'Arm', 'Arm': 'ForeArm', 'ForeArm': 'Hand', 'UpLeg': 'Leg', 'Leg': 'Foot', 'Foot': 'ToeBase'}[b]] if b not in ('Hand', 'ToeBase') else J[n] + np.array([.10 * sd * hand, 0, -.01] if b == 'Hand' else [.02 * sd, -.08, -.004]) * S
            B[n] = (PAR[n], J[n], t, WIDE[b] * S * thick)
        super().__init__(B); m.axes = dict(AX); m.nature = {}
    def has(m): return names()
    def _src(m, src, mirror=False):
        q, h = rots(_get(src, 'q_').astype(float)), _get(src, 'h_').astype(float)
        if mirror: ix = [_LN.index(n.replace('Left', '#').replace('Right', 'Left').replace('#', 'Right')) for n in _LN]; F = np.diag([-1.0, 1, 1]); q = F @ q[:, ix] @ F; h = h * [-1, 1, 1]
        return q, h
    def lend(m, name, src=None, slow=1.0, cut=None, loop=None, mirror=False, **kw):
        src = src or name; q, h = m._src(src, mirror); loop = (src in LOOPING and cut is None) if loop is None else loop
        if cut: a, b = int(round(cut[0] * 30)), min(len(q) - 1, int(round(cut[1] * 30))); q, h = q[a:b + 1], h[a:b + 1]
        n = len(q); secs = (n if loop else n - 1) / 30 * slow
        def f(u, p):
            t = u * (n if loop else n - 1); i = int(t); w = t - i; j = (i + 1) % n if loop else min(i + 1, n - 1); i = min(i, n - 1); D = q[i] * (1 - w) + q[j] * w; U, _, V_ = np.linalg.svd(D); m.lay(p, U @ V_, h[i] * (1 - w) + h[j] * w, u=u, s=u * secs, **{**m.nature, **kw})
        m.clip(name, secs, f, loop)
    def stand(m, p, src='idle', t=0.0, u=0.0, s=0.0, **kw):
        q, h = m._src(src); i = min(len(q) - 1, int(t * 30)); m.lay(p, q[i], h[i], u=u, s=s, **{**m.nature, **kw})
    def lay(m, p, D, h, crouch=0.0, wide=0.0, out=0.0, lean=None, also=None, less=None, u=0.0, s=0.0, feet=True):
        """one of the hero's poses on these bones: D how each bone is turned in the world, h where his hips are"""
        G = dict(zip(_LN, D)); 
        if less is not None: G = {n: _part(R_, less) if n not in ('LeftArm', 'RightArm', 'LeftForeArm', 'RightForeArm', 'LeftHand', 'RightHand', 'LeftShoulder', 'RightShoulder') else R_ for n, R_ in G.items()}
        for n in _LN: a = PAR[n]; p._put(n, G[n] if a is None else G[a].T @ G[n])
        d = (h - SRC['Hips']) * m.k; up_ = float(np.clip((h[2] - .45) / .35, 0, 1)); c = crouch * up_; p.move('Hips', *(d - [0, 0, c]))
        if out: [p.lift(x + 'Arm', out * up_) for x in ('Left', 'Right')]
        for b, v in (lean or {}).items(): p.rot(b, *(np.atleast_1d(v) * up_))
        if feet and (c or wide):
            W = {'Hips': h}
            for x in ('Left', 'Right'):
                for b in ('UpLeg', 'Leg', 'Foot'): n = x + b; W[n] = W[PAR[n]] + G[PAR[n]] @ (SRC[n] - SRC[PAR[n]])
                sd = 1 if x == 'Left' else -1; f = W[x + 'Foot']; base = m.J['Hips'] + d; t = base + (f - h) * m.k; t[2] = t[2] + (m.S * .083 - .083 * m.k); t[0] += sd * (wide * up_ + (m.J['LeftUpLeg'][0] - SRC['LeftUpLeg'][0] * m.k)); kn = W[x + 'Leg'] - (W[x + 'UpLeg'] + f) / 2; ln = np.linalg.norm(kn); fw = -G['Hips'][:, 1] * -1; pole = kn / max(ln, 1e-6) if ln > .02 else G['Hips'] @ np.array([.12 * sd, -1, 0]); p.ik.append(((x + 'UpLeg', x + 'Leg', x + 'Foot'), t, G[x + 'Foot'], pole))
        if also: also(u, p, s)
    # ---------------------------------------------------------------- flesh
    def wear(m, s, tau=None, only=None, smooth=3): W = m.weigh(s.p, only, tau or .020 * m.S); return m.smooth(s, W, smooth) if smooth else W
    def flesh(m, tris=3200, col='skin', chest=1.0, belly=1.0, hips=1.0, arms=1.0, fore=None, legs=1.0, calf=None, muscle=1.0, hunch=0.0, vox=None, shoulders=1.0, waist=1.0, neck=1.0, more=None):
        J, S = m.J, m.S; T = S * m.thick; fore = fore or arms; calf = calf or legs; lo = np.min([*J.values()], 0) - .28 * T; hi = np.max([*J.values()], 0) + .28 * T; f = Field(lo, hi, vox or .0145 * S); P = lambda n, x=0, y=0, z=0: J[n] + np.array([x, y, z]) * S; w = J['LeftArm'][0] / .192 / S      # how broad he is built
        sp = (J['Neck'][2] - J['Hips'][2]) / .545 / S      # how long his back
        f.ell(P('Hips', 0, .010, -.01), np.array([.158 * hips * (1 + w) / 2, .118 * hips, .115 * sp]) * T)
        f.ell(P('Spine', 0, -.004, .035 * sp), np.array([.128 * waist * (.5 + .5 * w), .100 * waist, .135 * sp]) * T, .05 * T)
        if belly != 1: f.ell(P('Spine', 0, -.03 * belly, .02 * sp), np.array([.125 * belly, .118 * belly, .120 * belly]) * T, .06 * T)
        f.ell(P('Spine2', 0, .004, -.005 * sp), np.array([.158 * chest * w, .118 * chest, .165 * sp]) * T, .05 * T); f.ell(P('Spine2', 0, .012 + hunch * .06, .105 * sp), np.array([.150 * w * chest, .085 * chest + hunch * .06, .075 * sp + hunch * .05]) * T, .05 * T)
        for x in (1, -1):
            s = 'Left' if x > 0 else 'Right'; f.ell(P('Spine2', x * .074 * w * chest, -.075 * chest, .015 * sp), np.array([.080 * w, .045, .060]) * T * chest * (.6 + .4 * muscle), .035 * T)      # the breast
            f.limb(P('Neck', x * .02, .008, .01), P(s + 'Arm', -x * .02, .006, .012), .040 * T * shoulders, .050 * T * shoulders, .04 * T)
            A, B, H = J[s + 'Arm'], J[s + 'ForeArm'], J[s + 'Hand']; f.ell(A + np.array([x * .012, 0, .004]) * S, np.array([.076, .072, .074]) * T * shoulders * (.75 + .25 * muscle), .045 * T); f.chain([A, lerp(A, B, .45), B], [.054 * T * arms, .055 * T * arms * (.8 + .2 * muscle), .043 * T * arms], .03 * T); f.chain([B, lerp(B, H, .32), H], [.044 * T * fore, .051 * T * fore * (.8 + .2 * muscle), .034 * T * fore], .02 * T)
            U, K, F_ = J[s + 'UpLeg'], J[s + 'Leg'], J[s + 'Foot']; f.chain([U + np.array([x * .012, 0, -.02]) * S, lerp(U, K, .35), K], [.095 * T * legs, .090 * T * legs, .060 * T * legs], .045 * T); f.ell(K + np.array([0, -.022, 0]) * S, np.array([.045, .042, .050]) * T * legs, .03 * T); f.chain([K, lerp(K, F_, .30) + np.array([0, .018, 0]) * T, F_ + np.array([0, .004, .02]) * S], [.056 * T * calf, .063 * T * calf, .040 * T * calf], .03 * T)
        f.limb(P('Neck', 0, .008, -.05), P('Head', 0, .0, .02), .062 * T * neck, .055 * T * neck, .035 * T)
        if more: more(f, m)
        return blob(f, tris, col, 1)
    def hand(m, side='Left', col='skin', fist=True, fingers=4, size=1.0, claws=None, tris=420, spread=1.0, claw=.045):
        """a chunky hand at the end of its arm; claws: a colour"""
        x = 1 if side == 'Left' else -1; k = m.S * m.big * size; O = m.J[side + 'Hand']; Q = lambda a, b, c: O + np.array([a * x, b, c]) * k; f = Field(O - .19 * k, O + .19 * k, .0068 * k); f.limb(Q(-.03, 0, 0), Q(.02, 0, .002), .036 * k, .036 * k); f.ell(Q(.052, 0, -.002), np.array([.050, .048, .029]) * k, .03 * k); ys = np.linspace(.036, -.036, fingers) if fingers > 1 else [0]; r = .0165 * (4 / fingers) ** .55; C_ = []
        for i, y in enumerate(ys):
            l = 1 - .10 * abs(i - (fingers - 1) * .55)
            if fist: f.chain([Q(.078, y, .006), Q(.078 + .042 * l, y * .96 - .003, -.004), Q(.078 + .046 * l, y * .90 - .006, -.042), Q(.090, y * .86 - .008, -.062)], [r * k, r * k, r * .95 * k, r * .85 * k], .008 * k); C_.append((Q(.078 + .046 * l, y * .90 - .006, -.048), V(-.5 * x, 0, -1)))
            else: a = y * 5 * spread; e = [Q(.080, y, .004), Q(.080 + .042 * l, y + a * .040, .002), Q(.080 + .078 * l, y + a * .085, -.018)]; f.chain(e, [r * k, r * .95 * k, r * .80 * k], .008 * k); C_.append((e[2], unit(e[2] - e[1])))
        if fist: f.chain([Q(.022, -.036, -.006), Q(.052, -.062, -.026), Q(.092, -.058, -.050)], [.020 * k, .018 * k, .015 * k], .012 * k)
        else: t = [Q(.022, -.032, -.004), Q(.045, -.068, -.016), Q(.072, -.092, -.030)]; f.chain(t, [.020 * k, .018 * k, .015 * k], .012 * k); C_.append((t[2], unit(t[2] - t[1])))
        o = [blob(f, tris, col)]
        if claws: o += [horn([p - d * .006 * k, p + d * claw * .55 * k + V(0, 0, -.004) * k, p + d * claw * k + V(0, 0, -.014) * k], r * .82 * k, 5, claws, 4) for p, d in C_]
        return fuse(o)
    def foot(m, side='Left', col='skin', size=1.0, toes=3, claws=None, tris=360, long=1.0, wide=1.0):
        x = 1 if side == 'Left' else -1; k = m.S * m.thick ** .5 * size; O = m.J[side + 'Foot']; z = -O[2] / k; Q = lambda a, b, c: O + np.array([a * x, b, c]) * k; f = Field(O - np.array([.16, .32 * long, O[2] / k + .03]) * k, O + np.array([.18, .14, .14]) * k, .0085 * k); f.limb(Q(0, 0, .06), Q(0, .004, -.01), .042 * k, .046 * k); f.ell(Q(0, .030, z + .040), np.array([.045 * wide, .055, .042]) * k, .03 * k); f.ell(Q(.006, -.055 * long, z + .036), np.array([.052 * wide, .100 * long, .040]) * k, .04 * k); C_ = []
        for i in range(toes): u = i / max(1, toes - 1) - .5 if toes > 1 else 0; r = .026 * (3 / max(toes, 1)) ** .4 * wide; a = Q(.012 - u * .080 * wide, (-.125 + .030 * (.5 - u) * 0 + .020 * abs(u)) * long, z + r * .95); f.limb(Q(.008 - u * .05 * wide, -.07 * long, z + .034), a, r * 1.05 * k, r * k, .014 * k); C_.append(a)
        f.halve(2, O[2] + z * k, 1); o = [blob(f, tris, col)]
        if claws: o += [horn([a, a + V(0, -.026, .008) * k, a + V(0, -.052, -.014) * k], .017 * k * wide, 5, claws, 4) for a in C_]
        return fuse(o)
    def hold(m, s, side='Right', slide=0.0, k=1.0):
        """a weapon (grip at the nought, z its length, +x its edge) in that fist"""
        x = 1 if side == 'Left' else -1; h = m.S * m.big; y = V(0, -1, 0) if x > 0 else unit(V(-.340, -.940, 0)); e = V(1, 0, 0) if x > 0 else unit(V(-.940, .340, 0)); M = np.stack([e, np.cross(y, e), y], 1); return at(s, m.J[side + 'Hand'] + np.array([.092 * x, -.016, -.033]) * h + y * slide, M, k)
def _part(M, k): ax = np.array([M[2, 1] - M[1, 2], M[0, 2] - M[2, 0], M[1, 0] - M[0, 1]]); s = np.linalg.norm(ax); a = math.degrees(math.atan2(s / 2, (np.trace(M) - 1) / 2)); return about(ax, a * k) if s > 1e-6 else M
