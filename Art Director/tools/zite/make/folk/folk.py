"""The people of the towns: a kit (Percy, AD's helper for folk, 2026-12-30).   from folk import *      brings the tailor's shop (armor_m/sew.py), the hero's body (B) and zw, rig, man with it; hats and things: gear.py
  p = Folk('miller', 'm', face=4, looks=dict(age=.6), skin='peach', eyes='sky', hair=('m1', 'silver'), beard=(3, 'silver'), build=STOUT)
  p.put(shirt(p, ..), belt(p, ..))          clothes: every function gives parts (Skin, weights); p.dye(...) the same for the cloth the game tints (the mesh `dye`, painted nearly white: DYE)
  p.save()                                  bends all to his build, paints it, hangs it on the hero's bones: meshes `body` and `dye`, movements idle talk work sit walk
ALL IS MADE ON THE HERO'S BODY as he stands (arms out, z up, front -y, left +x, SEAMS.md's heights), and only then bent to the build: so skin, clothes, hats and what is in the hand always follow.
A build: {'scale': {bone or 'Arm' for both sides: (x, y, z) or one number}, 'move': {bone: (x, y, z)}, 'belly': metres, 'bust': .., 'seat': .., 'hump': .., 'out': degrees his arms hang off him, 'lean': {bone: pitch}, 'size': the whole, 'legs': legs' length}
The hips stay where the hero's are (z .955) unless size or legs is said: so every movement of the game's fits. Children: full height in the file, the game makes them small (`tall`)."""
import os, sys, json, hashlib
_H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_H, os.path.join(_H, '..', 'armor_m'), os.path.join(_H, '..', 'hero'), os.path.join(_H, '..', 'weapons')]
from sew import *
import zw, heads
import hair as HA
from zw import _lin, _srgb
WORKF = os.path.join(AD, 'work', 'folk'); OUTF = os.path.join(AD, 'out', 'game', 'models', 'folk'); KEEP = os.path.join(WORKF, 'parts'); os.makedirs(KEEP, exist_ok=True)
DRY = not hasattr(sys.modules['openvdb'], 'FloatGrid')
_J = json.load(open(os.path.join(AD, 'out', 'game', 'models', 'hero', 'colours.json'))); SKINS = {q['name']: q['multiply'] for q in _J['skin']}; HAIRS = {q['name']: q['multiply'] for q in _J['hair']}; EYES = {q['name']: q['multiply'] for q in _J['eyes']}
HAIRS.update({'white': '#ffffff', 'ginger': '#ff8a3a', 'straw': '#ffd98a', 'black': '#3a3450', 'teal': '#4fc4b4', 'rose': '#f59ab8', 'grey': '#b8b4c4', 'red': '#d8482c', 'mint': '#a8e6cc', 'blue': '#6a86e0'}); EYES['green'] = EYES['leaf']; SKINS.update({'ghost': '#cfe6ff', 'ruddy': '#ffdccb', 'umber': '#6d4a3c'})
DYE = '#f6f0e6'      # the cloth the game tints
def mul(s, hexc, k=1.0): s.c = _srgb(_lin(s.c) * (1 - k + k * _lin(C(hexc)))); return s
# ---------------------------------------------------------------- lighter heads: the hero's own, with fewer corners
_strand, _cap, _braid, _patch, _ball, _coil = HA.strand, HA.cap, HA.braid, heads.patch, heads.ball_cap, HA.coil; _pipe = HA.pipe; LITE = [5, 5]
def _st(P, w, th=.012, tone=0.0, sex='m', seg=7, sides=7, **k): return _strand(P, w, th, tone, sex, min(seg, LITE[0]), LITE[1], **k)
HA.strand = _st
HA.cap = lambda tris=520, *a, **k: _cap(min(tris, 240), *a, **k)
HA.braid = lambda P, r, turns, seg=None, sex='m', tone=0.0, up=None, n=3, taper=.55, sides=5: _braid(P, r, turns, max(8, int((seg or turns * 6) * .72)), sex, tone, up, n, taper, 4)
heads.patch = lambda f, lo, hi, inside, out, tris, *a, **k: _patch(f, lo, hi, inside, out, max(56, int(tris * .5)), *a, **k)
heads.ball_cap = lambda c, r, d, a0, a1, rings, n, col: _ball(c, r, d, a0, a1, max(1, int(rings * .7)), max(6, int(n * .75)), col)
def _store(key, make):
    """what takes long is kept in work/folk/parts"""
    f = os.path.join(KEEP, key + '.npz')
    if os.path.exists(f):
        z = np.load(f); o = {}
        for n in z['names']: s = Skin(z[n + '.p'], z[n + '.f']); s.c, s.a, s.w, s.k, s.n = (z['%s.%s' % (n, q)] for q in 'cawkn'); o[str(n)] = (s, z[n + '.W'].astype(float))
        return o
    if DRY:      # a plain ball for a head Blender has not made yet
        m = B.hero('m'); o = {}
        for n in ('face', 'eyes', 'iris', 'brows') if key[:4] == 'face' else (key.split('_')[0],): b = ball((0, -.004, 1.690), (.088, .108, .125), '#ffffff', 10, 7) if n == 'face' else ball((0, .030, 1.720), (.105, .115, .110), '#ffffff', 10, 7) if n == 'hair' else ball((0, -.06, 1.66), .02, '#ffffff', 4, 3); b.normals(); o[n] = (b, m.solid(b, 'Head'))
        return o
    o = make(); d = {'names': np.array(list(o))}
    for n, (s, W) in o.items():
        s.n is None and s.normals(); d.update({n + '.p': s.p, n + '.f': s.f, n + '.c': s.c, n + '.a': s.a, n + '.w': s.w, n + '.k': s.k, n + '.n': s.n, n + '.W': W.astype(np.float32)})
    t = f + '.%d.npz' % os.getpid(); np.savez_compressed(t, **d); os.replace(t, f); return o
def hexc(c): return '#%02x%02x%02x' % tuple(int(round(float(np.clip(q, 0, 1)) * 255)) for q in C(c))      # any colour as text
def _key(*a): return hashlib.md5(json.dumps(a, sort_keys=True, default=str).encode()).hexdigest()[:10]
def merged(a, b): return {**a, **{k: ({**a[k], **v} if isinstance(a.get(k), dict) and isinstance(v, dict) else v) for k, v in b.items()}}
def face(sex, i, looks, tris=1500):
    P = merged((heads.MEN if sex == 'm' else heads.WOMEN)[i], looks or {})
    def make():
        m = B.hero(sex); h = heads.head(sex, P, tris); return {k: (h[k], m.solid(h[k], 'Head')) for k in ('face', 'eyes', 'iris', 'brows')}
    return _store('face_%s_%s' % (sex, _key(sex, P, tris)), make)
# ---- hair of the folk's own, beside the hero's twelve
def _r(n): return np.random.RandomState(n)
def bun(m, high=1.0, big=1.0, soft=0.0, sex='f'):
    """combed up into a round bun"""
    r = _r(13); L = [HA.cap(300, .012, .008)]; K = V(0, .098 + .030 * (1 - high), 1.797 - .085 * (1 - high))
    for i, az in enumerate((-72, -54, -38, -22, -7, 9, 25, 41, 57, 74)): q = HA.edge(az, .001); L.append(HA.strand(HA.lay(q, lambda p, t: (K - p) * [1.0 if t > .3 else -.1, 1, 1] + V(0, .04, .09 * (1 - t)), np.linalg.norm(K - q) * (1.22 - abs(az) * .0012), [.001, .013 + soft, .017 + soft, .017 + soft, .015, .012], 7, 1.0, sex), .0215, .0095, (-.6, .4, -.3, .6, -.1, .5, -.5, .3, -.4, .5)[i], sex, seg=7, wp=(.6, .95, 1, .95, .75, .5)))
    for x in (1, -1):
        for y, z in ((.012, 1.704), (.046, 1.690), (.064, 1.645)): q = V(x * .09, y, z); L.append(HA.strand(HA.lay(q, lambda p, t: K - p, np.linalg.norm(K - q) * 1.15, [.002, .011, .013, .012, .010], 6, 1.0, sex), .0205, .0085, HA.jit(r, .8), sex, seg=6, wp=(.6, 1, .95, .8, .5)))
    for x in (-.026, .026): q = V(x, .108, 1.612); L.append(HA.strand(HA.lay(q, lambda p, t: K - p, .20 * (.6 + .4 * high), [.002, .010, .012, .010], 6, 1.0, sex), .0225, .0085, HA.jit(r, .8), sex, seg=6, wp=(.6, 1, .95, .8, .5)))
    o = K + V(0, .020, .022 * high) * big; b = ball(o, (.052 * big, .046 * big, .048 * big), HA.MID, 10, 7); a = np.arctan2(b.p[:, 2] - o[2], b.p[:, 0]); q = np.linalg.norm(b.p - o, axis=1); dye(b, HA.DARK, ss(.2, .8, np.sin(a * 2 + (b.p[:, 1] - o[1]) * 90)) * .6); dye(b, HA.LIGHT, ss(.4, .9, np.sin(a * 2 + 1.6 + (b.p[:, 1] - o[1]) * 90)) * .5); L.append(b)
    if soft or sex == 'f':
        for x in (1, -1): HA.frame(L, r, sex, x, x * .052, 1.60 + .02 * (x > 0), .5, .0095, .012, -.066, 1.772)
    return HA.done(m, L)
def wreath(m, sex='m', ln=.075, low=6):
    """bald above, a wreath of hair from ear to ear"""
    r = _r(5); L = []
    for row, (el, n, l) in enumerate(((14 + low, 11, ln), (-4 + low, 10, ln * .95))):
        for i in range(n): az = 84 + (i + .5 * (row % 2)) / (n - .5) * 192; p = HA.on(az, el + HA.jit(r, 3)); g = HA.jit(r, .3); L.append(HA.strand(HA.lay(p, lambda p, t: V(p[0] * 3 + g, .35, -1 + .5 * t), l * r.uniform(.85, 1.2), [.002, .014, .018, .020, .026], 5, .9, sex), .0215, .0125, HA.jit(r, .9), sex, seg=5))
    return HA.done(m, L)
def tails(m, sex='f', y=.03, z=1.735, drop=.20, w=.026, plait=False):
    """a soft fringe and a bunch at each side: springing tails, or plaits that stand out"""
    r = _r(3); L = [HA.cap(300, .016, .012)]
    for i, x in enumerate((-.080, -.059, -.037, -.014, .010, .033, .055, .077)): L.append(HA.strand(HA.lay(V(x * .55, -.026, 1.838 - abs(x) * .2), lambda p, t: V((x - p[0]) * 9, -1.2 + .9 * t, .45 - 2.3 * t), .140 - abs(x) * .12, [.010, .026, .030, .024, .017, .013], 7, 1.0, sex), .0190, .0095, (.5, -.4, .7, -.3, .6, -.5, .4, -.2)[i], sex, seg=6, wp=(.5, .9, 1, 1, .9, .40), tp=(.4, .9, 1, .9, .7, .3)))
    for x in (1, -1):
        K = V(x * .100, y, z)
        for a in (-70, -30, 12, 60, 105): q = HA.on(180 + x * -8, 30 + a * .55) * [0, 1, 1] + V(x * .010, 0, 0); L.append(HA.strand(HA.lay(q, lambda p, t: K - p, np.linalg.norm(K - q) * 1.2, [.012, .020, .018, .012, .008], 6, 1.0, sex), .0240, .0100, HA.jit(r, .8), sex, seg=5, wp=(.7, 1, .95, .7, .4)))
        for y0 in (-.045, -.005): q = HA.on(x * (62 if y0 < -.02 else 88), 20); L.append(HA.strand(HA.lay(q, lambda p, t: K - p, np.linalg.norm(K - q) * 1.1, [.003, .012, .010], 4, 1.0, sex), .0180, .0080, HA.jit(r, .6), sex, seg=4))
        L.append(HA.tie(K + V(x * .010, 0, 0), V(x, 0, -.1), .0185, '#ffffff', .009))
        if plait: P = [K + V(x * .008, 0, 0), K + V(x * .045, .004, -.004), K + V(x * .082, .006, -.050), K + V(x * .092, .0, -.115), K + V(x * .105, -.004, -.165)]; L.append(HA.braid(P, .0205, 2.6, 17, sex, up=lambda q: V(0, -1, .2), taper=.7)); L.append(HA.tie(P[-1], V(x * .2, 0, -1), .0130, '#ffffff', .007)); L.append(HA.strand([P[-1], P[-1] + V(x * .010, 0, -.025), P[-1] + V(x * .004, 0, -.050)], .015, .012, .5, sex, up=V(0, -1, 0), wp=(.6, 1.1, .1), tp=(.7, 1, .1), seg=3))
        else:
            for i in range(6): a = i / 6 * TAU; u = V(0, math.cos(a), math.sin(a)); o = K + V(x * .012, 0, 0) + u * .008; L.append(HA.strand(np.array([o, o + V(x * .050, 0, .030) + u * .026, o + V(x * .085, 0, -.030) + u * .034, o + V(x * .080, 0, -drop * .62) + u * .030, o + V(x * (.095 + .02 * u[1]), 0, -drop * (.95 + .12 * u[2])) + u * .008]), w, .0150, HA.jit(r, .9), sex, seg=5, up=lambda q, u=u: unit(V(x * .3, u[1], u[2] + .01)), wp=(.45, 1, 1.05, .85, .08), tp=(.6, 1, 1, .8, .1)))
    return HA.done(m, L)
def bowl(m, sex='m'):
    """a round crop, cut round a bowl"""
    r = _r(8); L = [HA.cap(300, .018, .014)]; c = HA.on(180, 74)
    for i in range(18): az = i / 18 * 360 + 10; a = math.radians(az); u = V(math.sin(a), -math.cos(a), 0); p = c + u * .030; fr = abs(az % 360 - 180) > 130; L.append(HA.strand(HA.lay(p, lambda p, t: u * (1.2 - 1.8 * ss(.55, 1, t)) + V(0, 0, -.1 - 3 * ss(.05, .55, t)), .165 if fr else .205, [.012, .026, .031, .030, .026, .016], 8, 1.0, sex), .0290, .0125, HA.jit(r, .9), sex, seg=5, wp=(.35, .8, 1, 1.1, 1.05, .55), tp=(.4, .9, 1, 1, .9, .3)))
    return HA.done(m, L)
MORE = dict(bun=bun, wreath=wreath, tails=tails, bowl=bowl)
def hair_(sex, name, **k):
    def make():
        LITE[:] = k.pop('lite', [5, 5]); cs = k.pop('coils', None); rp = k.pop('ropes', None); HA.pipe = _pipe if rp is None else (lambda P, r, n=8, seg=None, *a, **q: _pipe(P, r, rp[0], max(3, int((seg or 6) * rp[1])), *a, **q)); HA.coil = _coil if cs is None else (lambda P, R_, r_, turns, sides=5, seg=None, *a, **q: _coil(P, R_, r_ * 1.12, turns, cs[0], max(4, int((seg or turns * 7) * cs[1])), *a, **q)); m = B.hero(sex); HA._rs = np.random.RandomState(5)
        if name in MORE: s, W = MORE[name](m, sex=sex, **k)
        else: m2 = B.hero(name[0]); s, W = HA.hair(m2, int(name[1]))
        LITE[:] = [5, 5]; return {'hair': (s, W)}
    return _store('hair_%s_%s' % (name, _key(sex, name, k)), make)['hair']
def beard_(i, lite=(5, 5)):
    def make():
        LITE[:] = lite; HA._rs = np.random.RandomState(5); _m = HA.mass; HA.mass = lambda grow, tris, *a, **k: _m(grow, int(tris * .5), *a, **k); _t = HA.tuft; HA.tuft = lambda P, w, th, tone: _strand(P, w, th, tone, up=lambda q: HA.jn(q)[0] if q[2] > 1.55 else unit(V(q[0] * 3, -1, .1)), seg=4, sides=4)
        s, W = HA.beard(B.hero('m'), i); HA.mass, HA.tuft = _m, _t; LITE[:] = [5, 5]; return {'beard': (s, W)}
    return _store('beard_%d_%s' % (i, _key(lite)), make)['beard']
# ---------------------------------------------------------------- builds
PLAIN = {}
STOUT = dict(scale=dict(Hips=(1.16, 1.10, 1), Spine=(1.20, 1.16, 1), Spine1=(1.17, 1.13, 1), Spine2=(1.12, 1.10, 1), Arm=(1, 1.20, 1.20), ForeArm=(1, 1.13, 1.13), Hand=1.05, UpLeg=(1.14, 1.14, 1), Leg=(1.13, 1.13, 1), Foot=1.05, Neck=(1.18, 1.18, 1), Head=1.05), belly=.085, out=9)
PLUMP = dict(scale=dict(Hips=(1.13, 1.10, 1), Spine=(1.22, 1.14, 1), Spine1=(1.14, 1.10, 1), Spine2=(1.08, 1.08, 1), Arm=(1, 1.18, 1.18), ForeArm=(1, 1.10, 1.10), UpLeg=(1.10, 1.10, 1), Leg=(1.08, 1.08, 1), Neck=(1.12, 1.12, 1), Head=1.05), belly=.035, bust=.028, seat=.03, out=7)
THIN = dict(scale=dict(Hips=(.92, .92, 1), Spine=(.90, .90, 1), Spine1=(.88, .90, 1), Spine2=(.90, .90, 1.0), Arm=(1.02, .86, .86), ForeArm=(1.02, .88, .88), UpLeg=(.90, .90, 1), Leg=(.88, .88, 1), Neck=(.92, .92, 1.0)))
BROAD = dict(scale=dict(Hips=(1.06, 1.06, 1), Spine=(1.12, 1.08, 1), Spine1=(1.18, 1.12, 1), Spine2=(1.22, 1.14, 1), Arm=(1, 1.24, 1.24), ForeArm=(1, 1.22, 1.22), Hand=1.12, UpLeg=(1.10, 1.10, 1), Leg=(1.10, 1.10, 1), Foot=1.06, Neck=(1.22, 1.16, .95), Head=1.0), out=5)
CHILD = dict(scale=dict(Hips=(.92, 1.0, .96), Spine=(1.0, 1.08, .86), Spine1=(.94, 1.03, .84), Spine2=(.86, .95, .84), Shoulder=(.86, 1, 1), Arm=(.76, 1.02, 1.02), ForeArm=(.76, 1.04, 1.04), Hand=1.0, UpLeg=(1.0, 1.0, 1), Leg=(1.04, 1.04, 1), Foot=(1.14, 1.14, 1), Neck=(.86, .86, .62), Head=1.58), belly=.020, out=3)
BENT = dict(scale=dict(Hips=(.96, 1.0, 1), Spine=(1.0, 1.06, .97), Spine1=(.96, 1.04, .94), Spine2=(.94, 1.0, .90), Shoulder=(.92, 1, 1), Arm=(.98, .90, .90), ForeArm=(.98, .90, .90), Hand=1.06, UpLeg=(.92, .92, 1), Leg=(.90, .90, 1), Neck=(.90, .90, .8), Head=1.10), move=dict(Spine1=(0, .01, 0), Spine2=(0, -.018, -.006), Neck=(0, -.066, -.030), Head=(0, -.060, -.028)), hump=.085, belly=.03, lean=dict(Spine1=6, Spine2=4))
def build(base, **k):
    """a build with changes: build(STOUT, belly=.1, scale=dict(Head=1.1))"""
    return merged(base, k)
def sides(m, b): return [b] if b in m.bones else ['Left' + b, 'Right' + b]
class Bend:
    """the hero's rest pose bent to a build: joints and corners alike"""
    def __init__(s, m, bd):
        s.m = m; s.bd = bd; s.S = {b: np.ones(3) for b in m.order}; mv = {b: np.zeros(3) for b in m.order}; legs = bd.get('legs', 1.0); size = bd.get('size', 1.0)
        for b, v in bd.get('scale', {}).items():
            for n in sides(m, b): s.S[n] = np.broadcast_to(np.asarray(v, float), 3).copy()
        for b, v in bd.get('move', {}).items():
            for n in sides(m, b): mv[n] = np.asarray(v, float) * [side_(n) if n != b and side_(n) else 1, 1, 1]
        for n in m.order:      # what hangs goes with what it hangs on
            if n in B.HANG and m.bones[n][0] in ('Spine2', 'Head'): s.S[n] = s.S[m.bones[n][0]] * [1, 1, 1]
            elif n in B.HANG: s.S[n] = s.S[m.bones[n][0]]
        if legs != 1:
            for n in ('LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg'): s.S[n] = s.S[n] * [1, 1, legs]
        s.old = {n: v.copy() for n, v in m.head.items()}; new = {}
        for n in m.order: p = m.bones[n][0]; new[n] = (s.old[n] if p is None else new[p] + s.S[p] * (s.old[n] - s.old[p])) + mv[n]
        dz = new['LeftFoot'][2] - s.old['LeftFoot'][2] * s.S['LeftFoot'][2] if legs != 1 else 0.0; s.new = {n: (v - [0, 0, dz]) * size for n, v in new.items()}
        s.size = size
    def push(s, p, W):
        bd = s.bd; ix = s.m.ix; t = sum(W[ix(b)] for b in ('Hips', 'Spine', 'Spine1', 'Spine2')) + (W[ix('LeftUpLeg')] + W[ix('RightUpLeg')]) * ss(.45, .80, p[:, 2]); q = p.copy(); r = p - [0, .012, 0]; d = r * [1, 1, 0]; d = d / np.maximum(np.linalg.norm(d, axis=1), .03)[:, None]; f = np.clip(-d[:, 1], 0, 1); z = p[:, 2]
        if bd.get('belly'): g = np.where(z > 1.06, np.exp(-((z - 1.06) / .135) ** 2), np.exp(-((z - 1.06) / .22) ** 2)); q += d * (bd['belly'] * g * t * (.30 + .70 * f))[:, None]
        if bd.get('bust'): q += np.stack([0 * z, -np.ones(len(z)), 0 * z], 1) * (bd['bust'] * np.exp(-((z - 1.325) / .075) ** 2) * ss(.0, .06, -p[:, 1]) * ss(.19, .13, np.abs(p[:, 0])) * t)[:, None]
        if bd.get('seat'): q += np.stack([0 * z, np.ones(len(z)), 0 * z], 1) * (bd['seat'] * np.exp(-((z - .92) / .12) ** 2) * ss(.0, .06, p[:, 1]) * t)[:, None]
        if bd.get('hump'): q += np.stack([0 * z, np.ones(len(z)), .25 + 0 * z], 1) * (bd['hump'] * np.exp(-((z - 1.40) / .13) ** 2) * ss(-.02, .06, p[:, 1]) * ss(.24, .12, np.abs(p[:, 0])) * (W[ix('Spine1')] + W[ix('Spine2')]))[:, None]
        return q
    def points(s, p, W):
        q = s.push(p, W); o = np.zeros_like(p)
        for i, b in enumerate(s.m.order):
            w = W[i]; j = w > 0
            if j.any(): o[j] += w[j, None] * (s.new[b] + (q[j] - s.old[b]) * s.S[b] * s.size)
        return o
    def skin(s, k, W):
        n = k.n if k.n is not None else k.normals(); a = np.where(np.abs(n[:, 2:3]) < .9, [[0, 0, 1.0]], [[1.0, 0, 0]]); t = unit(np.cross(n, a)); u = np.cross(n, t); e = .002; p = s.points(k.p, W); A, B_ = s.points(k.p + t * e, W) - p, s.points(k.p + u * e, W) - p; k.n = unit(np.cross(A, B_)); k.p = p; return k
    def bones(s):
        m = s.m
        for n in m.order: tip = m.tip[n]; m.tip[n] = s.new[n] + (tip - s.old[n]) * s.S[n] * s.size; m.head[n] = s.new[n]
        for n in m.J: m.J[n] = m.head[n].copy()
        m.S = s.size; m.k = m.J['Hips'][2] / .955
_rays = zw.rays_; _last = {}
def _raysk(s, *a, **k): o = _rays(s, *a, **k); _last['o'] = o; return o
zw.rays_ = _raysk
def flat_(L):
    if L is None: return
    if isinstance(L, list):
        for q in L: yield from flat_(q)
    else:
        k, W = L; yield (fuse(list(k)) if isinstance(k, (list, tuple)) else k, W)
_OV = {}
def over_(c):
    """his body as cloth lies on it, the hollows filled (as body_ does): what is laid ON his clothes is measured from this"""
    if c.sex not in _OV: q = Field.__new__(Field); q.__dict__ = {**c.f.__dict__, 'd': np.clip(c.f.d, -.05, .06)}; q.smooth(14); f = Field.__new__(Field); f.__dict__ = {**c.f.__dict__, 'd': np.minimum(c.f.d, q.d + .0078).astype(np.float32)}; _OV[c.sex] = f
    o = Cut.__new__(Cut); o.__dict__ = {**c.__dict__, 'f': _OV[c.sex]}; R_ = _OV.get(c.sex + 'r')
    if R_ is None: T, Z = np.meshgrid(rad(c.th), c.zz, indexing='ij'); R_ = o.ray(np.stack([T * 0, T * 0 + .012, Z], -1).reshape(-1, 3), np.stack([np.sin(T), -np.cos(T), T * 0], -1).reshape(-1, 3), 0.0, .30).reshape(T.shape); R_ = _OV[c.sex + 'r'] = np.where(c.zz[None] > 1.2, np.minimum(R_, .225), R_)
    o.R0 = R_; return o
class Folk:
    def __init__(p, id_, sex='m', face_=1, looks=None, skin='fair', eyes='brown', hair=None, beard=None, brows=None, build=None, tint=None, clips=None, hands=True, tris=1400, hat=None):
        p.id, p.sex, p.c = id_, sex, Cut(sex); p.over = over_(p.c); p.m = p.c.m; p.build = build or {}; p.L = []; p.D = []; p.done = []; p.tint_ = tint; p.how = clips or {}; p.skin = SKINS.get(skin, skin); p.look = {}
        F_ = face(sex, face_, looks, tris); ey = EYES.get(eyes, eyes); hc = lambda q: HAIRS.get(q, q); hc_ = hc(brows or (hair[1] if hair else 'chestnut')); p.hc = hc(hair[1]) if hair else hc_
        for n, col in (('face', p.skin), ('eyes', None), ('iris', ey), ('brows', hc_)): s, W = F_[n]; col and mul(s, col); p.done.append((n, s, W))
        if hair: s, W = hair_(sex, hair[0], **(hair[2] if len(hair) > 2 else {})); keepc = (s.c.min(1) > .985); c0 = s.c.copy(); mul(s, p.hc); p.done.append(('hair', s, W))
        if beard: s, W = beard_(beard[0]); mul(s, hc(beard[1] if len(beard) > 1 else hair[1])); p.done.append(('beard', s, W))
        if hands: p.put(hands_(p))
    def part(p, n): return next((q for q in p.done if q[0] == n), None)
    def put(p, *L): p.L += [q for l in L for q in flat_(l)]; return p
    def dye(p, *L): p.D += [q for l in L for q in flat_(l)]; return p
    def under(p, z=1.762, tilt=9, r=(.112, .132), keep_=0.0, drop=.018, c=(0, .012), names=('hair',)):
        """hair under a hat: what would come through the hat is pressed in, what is hidden is left out. z: the hat's lower edge over the middle, tilt: degrees its back lies lower"""
        for i, (n, s, W) in enumerate(p.done):
            if n not in names: continue
            y = s.p[:, 1] - c[1]; h = s.p[:, 2] - (z - y * math.tan(rad(tilt))); f = h[s.f].min(1) < drop; q = np.stack([s.p[:, 0] / r[0], y / r[1]], 1); l = np.linalg.norm(q, axis=1); k = np.where(h > -.004, np.minimum(1, .985 / np.maximum(l, 1e-6)), 1); s.p[:, 0] *= k; s.p[:, 1] = c[1] + y * k; s.p[:, 2] -= np.maximum(0, h - drop) * .8; o, WW = cut_(s, f, W); p.done[i] = (n, o, WW)
        return p
    def without(p, name, where):
        """leaves out the faces of the hair (or the like) whose middle is where where(p) is true"""
        for i, (n, s, W) in enumerate(p.done):
            if n == name: o, WW = cut_(s, ~where(s.p[s.f].mean(1)), W); p.done[i] = (n, o, WW)
        return p
    def lit(p, a=.85, names=('face',)):
        """a face in the shade of a hat or a veil: its skin shines a little by itself (a: 1 not at all)"""
        for n, s, _ in p.done:
            if n in names: s.a = np.minimum(s.a, a)
        return p
    def save(p, out=None, clips=True):
        m = p.m; N = len(m.order); bend = Bend(m, p.build); W_ = lambda k, w: m.solid(k, w) if isinstance(w, str) else np.asarray(w)
        for n, k, w in p.done:      # hair and face were painted when they were made
            assert w.shape[1] == len(k.p), n
        A = [(k, W_(k, w)) for k, w in p.L]; D = [(k, W_(k, w)) for k, w in p.D]; H = [(k, w) for _, k, w in p.done]; al = A + D + H
        for k, w in al: assert w.shape == (N, len(k.p)), (p.id, w.shape, len(k.p)); k.n is None and k.normals()
        s = fuse([k for k, _ in al]); W = np.concatenate([w for _, w in al], 1); W = W / np.maximum(W.sum(0), 1e-9); a0 = s.a.copy(); keep_ = np.clip(s.k, 0, 1).copy(); bend.skin(s, W); na, nd, nh = (sum(len(k.p) for k, _ in q) for q in (A, D, H)); c0 = s.c.copy(); s.a = a0 * (1 - .85 * keep_); s.leaf = False
        finish(s, ao=.62, reach=.085, edge=.36, sun=.28, low=.36, brush=.42, ground=None, rays=12); s.a = a0; h = slice(na + nd, None); o = _last['o'][h]; s.c[h] = dusky(c0[h], ss(.30, .95, o) * .32 * np.clip(a0[h], 0, 1)); s.k[:] = 0; s.w[:] = 0; bend.bones()
        def sub(i0, i1): f = s.f[(s.f[:, 0] >= i0) & (s.f[:, 0] < i1)] - i0; q = Skin(s.p[i0:i1], f); q.c, q.a, q.n = s.c[i0:i1], s.a[i0:i1], s.n[i0:i1]; return q
        body = fuse([sub(0, na), sub(na + nd, na + nd + nh)]); body.k[:] = 0; m.add('body', body, np.concatenate([W[:, :na], W[:, na + nd:]], 1)); nD = 0
        if nd: q = sub(na, na + nd); m.add('dye', q, W[:, na:na + nd]); nD = len(q.f)
        t = {n: len(k.f) for n, k, _ in p.done}; print('  %-14s %5d triangles: clothes and things %d, dye %d, %s' % (p.id, len(body.f) + nD, sum(len(k.f) for k, _ in A), nD, ' '.join('%s %d' % q for q in t.items())), flush=True)
        if clips: p.moves()
        d = out or OUTF; os.makedirs(d, exist_ok=True); m.save(os.path.join(d, p.id + '.glb')); return p
    def moves(p):
        m = p.m; b = p.build; out = b.get('out', 0); lean = b.get('lean', {}); h = p.how; m.nature = dict(out=out, lean=lean)
        for n, d in (('idle', 'idle'), ('talk', 'talk'), ('work', 'work'), ('sit', 'sit'), ('walk', 'walk')):
            q = h.get(n, d); q = dict(src=q) if isinstance(q, str) else dict(q)
            if q.get('src') is None: continue
            m.lend(n, loop=True, **q)
def cut_(s, f, W=None):
    """only the faces f of a skin (with its weights)"""
    s.n is None and s.normals(); F_ = s.f[f]; u, inv = np.unique(F_, return_inverse=True); o = Skin(s.p[u], inv.reshape(-1, 3)); o.c, o.a, o.w, o.k, o.n = s.c[u], s.a[u], s.w[u], s.k[u], s.n[u]; return o if W is None else (o, W if isinstance(W, str) else W[:, u])
def where_(part, fn):
    """the faces of a part whose middle passes fn(points)"""
    s, W = part; return cut_(s, fn(s.p[s.f].mean(1)), W)
# ---------------------------------------------------------------- his skin: hands, forearms, the open neck
def hands_(p, tris=250):
    s = B.fist(p.sex, 'Left', tris); mul(s, p.skin); return pair((s, 'LeftHand'))
def forearms(p, x0=.47, side='both', col=None):
    """bare from a rolled sleeve to the wrist"""
    N = cuff(p.c, x0, .752, .000, -.002, n=9, m=4); s, W = N.skin(B.BASE if col is None else col, fold=0); col is None and mul(s, p.skin); q = (s, W); return pair(q) if side == 'both' else q if side == 'Left' else twin(q)
def bare(p, z0=1.36, tris=170, x=.13):
    """the skin of neck and breast, for an open collar"""
    c = p.c; f = crop(c.f, (-x - .03, -.18, z0 - .03), (x + .03, .16, 1.58)); X, Y, Z = f.grid()[1:]; f.d = np.maximum(f.d - .002, np.maximum(np.maximum(z0 - Z, Z - 1.56), np.abs(X) - x)).astype(np.float32); s = lump(f, tris); deep = c.f.at(s.p) < -.004; s = cut_(s, ~deep[s.f].all(1)); paint_(s, B.BASE); mul(s, p.skin); return (s, c.wear(s.p))
# ---------------------------------------------------------------- clothes
def top(p, col='linen', out=.014, z0=.96, neck=1.535, vneck=0.0, x1=.27, tris=560, more=None, keep=None, squash=.35):
    """a shirt's or bodice's body. keep(points): which faces stay (those under a vest are left out)"""
    s, W = worn(p.c, body_(p.c, out, tris, z0, x1, neck, col, more, vneck, 1, squash)); return (s, W) if keep is None else cut_(s, keep(s.p[s.f].mean(1)), W)
_S0 = (.185, .006, .006)      # a sleeve begins under the shirt's edge, close to the arm
SLV = dict(long=[_S0, (.240, .017, .020), (.36, .022, .034), (.52, .030, .056), (.64, .030, .064), (.705, .010, .014)], close=[_S0, (.245, .015, .016), (.47, .014, .016), (.71, .009, .009)], rolled=[_S0, (.245, .018, .020), (.34, .026, .040), (.46, .030, .042), (.485, .022, .026)], short=[_S0, (.235, .022, .024), (.29, .030, .044), (.36, .016, .020)], wide=[_S0, (.245, .019, .022), (.36, .024, .036), (.52, .040, .074), (.66, .055, .130)], puff=[_S0, (.215, .034, .034), (.26, .060, .070), (.34, .058, .066), (.40, .012, .014)], coat=[_S0, (.245, .024, .025), (.40, .026, .036), (.60, .030, .042), (.70, .030, .040)])
def sleeves(p, kind='long', col='linen', cuffcol=None, n=11, m=6, amp=.004, k=4, lining=None, roll=None, seed=1, droop=38, slant=.0, side='both', prof=None, x0=.185):
    """a pair of sleeves; roll: the colour of the thick turned-up edge; lining for wide ones"""
    pr = prof or SLV[kind]; N = sleeve(p.c, pr, n, m, droop, slant, k, amp, seed, x0=x0); lab = None; q = N.skin(col, fold=.6, hem=.012 if kind in ('wide', 'coat') else None, lining=lining); q = [q] if isinstance(q, tuple) else q; o = [*q]; xe = pr[-1][0]
    if cuffcol: o.append(cuff(p.c, xe - .045, xe + .022, pr[-1][1] + .006, pr[-1][1] + .010, n=10, m=3).skin(cuffcol, hem=.010, fold=.0))
    if roll: o += ring_on_arm(p, xe - .006, .030, roll)
    o = [z for q_ in o for z in (q_ if isinstance(q_, list) else [q_])]; return pair(o) if side == 'both' else o if side == 'Left' else twin(o)
def ring_on_arm(p, x, w, col, r0=.014, r1=.018, n=11):
    """a thick turned-up edge, a wrap, a bracelet round the left arm at x"""
    N = cuff(p.c, x - w, x + w, r0, r0, n=n, m=5, rows=[0, .12, .5, .88, 1]); a = p.c.arm; o = np.array([-.010, r1 - r0 + .004, r1 - r0 + .010, r1 - r0 + .004, -.010]); mid = N.P.mean(1, keepdims=True); d = unit((N.P - mid) * [0, 1, 1]); N.P = N.P + d * o[:, None, None]; N._n = None; q = N.skin(col, fold=0); return [q] if isinstance(q, tuple) else q
def skirt(p, col='linen', a=.33, z0=1.0, z1=.12, n=30, m=6, k=8, amp=.020, seed=1, hem=None, hemcol=None, under=None, bands=None, back=.92, ramp=None, front=.62, snug=.020, prof=None):
    """a skirt to z1; a: half its width at the ground; bands: [(from, to, colour)] parts of its length; hem: a function of the angle; prof: its outline said outright, [(z, half its width, before, behind)] from below upward"""
    pr = prof or [q for q in flare(a, front, back)]; H = Hang(p.c, pr, snug); T = list(np.linspace(0, 1, m)); lab, cols = None, None
    if hemcol or bands:
        bs = list(bands or []) + ([(.90, 1.0, hemcol)] if hemcol else []); T = sorted({round(t, 3) for t in T if not any(abs(t - e) < .05 for b in bs for e in b[:2])} | {e for b in bs for e in b[:2]}); cols = [col] + [b[2] for b in bs]; lab = np.zeros((len(T) - 1, n), int)
        for i in range(len(T) - 1):
            for j, b in enumerate(bs):
                if b[0] - 1e-6 <= T[i] and T[i + 1] <= b[1] + 1e-6: lab[i] = j + 1
    N = cone(p.c, H, z0, n, len(T), k=k, amp=amp, seed=seed, hem=hem, rows=T, z1=z1); N.hang = H; q = N.skin(col, lab, cols, fold=.65, hem=.014, ramp=ramp, lining=under); return (q if isinstance(q, list) else [q]), N
def parted(puff=None, top=.83, w=.022):
    """wide trousers with daylight between the legs"""
    return lambda X, Y, Z: (puff(X, Y, Z) if puff else 0) * (1 - np.exp(-(X / (w * 2)) ** 2) * ss(top + .03, top - .05, Z)) - .060 * np.exp(-(X / w) ** 2) * ss(top + .02, top - .04, Z)
def pants(p, col, z0=.20, wide=.018, out=.020, tris=560, z1=1.05, full=.62): return trousers(p.c, out, tris, col, z0, z1, parted(lambda X, Y, Z: wide * ss(1.0, full, Z)))
def hose(p, col='#8a5a3a', out=.012, z0=.24, tris=480, puff=None, z1=1.03): return trousers(p.c, out, tris, col, z0, z1, parted(puff))
def slops(p, col, z0=.42, wide=.030, tris=520):
    """wide breeches gathered below the knee"""
    return trousers(p.c, .014, tris, col, z0, 1.03, parted(lambda X, Y, Z: wide * ss(z0, z0 + .09, Z) * ss(.98, .80, Z)))
def leg_net(p, Z, out=.010, n=10, far=.094):
    """his left leg from height to height (Z falling, .80 to .10), rows exactly where they are said; out: a number or one for each row"""
    J = p.c.J; Z = np.asarray(Z, float); out = np.broadcast_to(np.asarray(out, float), Z.shape); th = np.arange(n) / n * TAU; O = np.array([[np.interp(z, [J['LeftFoot'][2], J['LeftLeg'][2], .918], [J[q][i] for q in ('LeftFoot', 'LeftLeg', 'LeftUpLeg')]) for i in (0, 1)] + [z] for z in Z]); o = np.repeat(O, n, 0); d = np.tile(np.stack([np.sin(th), -np.cos(th), 0 * th], 1), (len(Z), 1)); q = o + d * p.c.ray(o, d, 0.0, far)[:, None]; P = (q + d * np.repeat(out, n)[:, None]).reshape(len(Z), n, 3); W = own_side(p.c, p.c.wear(q), q); N = Net(P, W, True, False, np.degrees(th)); N.up = _in(N); return N
def _in(N): N._n = None; N.up = False; c = N.P.mean(1, keepdims=True); q = bool(((N.N * (N.P - c)).sum(-1)).mean() < 0); N._n = None; return q
def leg_rings(p, rows, n=10):
    """both legs in rings of colour: rows [(from height, colour, off the skin) .. (last height, None, off)]; clean edges, for stripes and stockings"""
    N = leg_net(p, [r[0] for r in rows], [r[2] for r in rows], n); cols = [r[1] for r in rows[:-1]]; return pair(N.skin(cols[0], np.repeat(np.arange(len(cols))[:, None], n, 1), cols, fold=0))
def leg_band(p, z, h, col, out=.040, w=.012, n=11):
    """a thick turned-down edge round each boot (or a garter), its upper edge at z"""
    N = leg_net(p, [z + .002, z + .004, z - h * .35, z - h * .9, z - h], [out - .022, out, out + w, out + w * .8, out - .015], n); return pair(N.skin(col, fold=0))
def shoes(p, col='leather', z1=.36, top=None, toe=.012, up=.010, wide=.006, tris=460, sole='#5a3a44', slant=0.0, out=.020):
    b = boots(p.c, z1, out, tris, toe, up, sole, col, None, wide, 0, slant); return [b] + (leg_band(p, z1 + .006, top[0], top[1], out + wide + .010) if top else [])
def stockings(p, col, z0=.06, z1=.52, tris=300): return leg_rings(p, [(z, col, .006) for z in np.linspace(z1, max(z0, .09), 6)[:-1]] + [(max(z0, .09), None, .006)])
def belt(p, col='leather', z=1.02, h=.055, out=.030, buckle='gold', n=20, hang=None, ang=0, tilt=0.0, size=.045):
    N = band(p.c, z - h / 2, z + h / 2, out, .012, n, tilt=tilt, hang=hang); N._n = None; q = N.skin(col, fold=0); o = [q] if isinstance(q, tuple) else list(q)
    if buckle: o.append(on_waist(p, buckle_(size, buckle), ang, z - tilt * math.cos(rad(ang)), out + .014, hang));
    return o
def buckle_(r=.045, kind='gold'): o = crisp(slab(circle(r, 8, k=.86), .016, .006), 30); i = slab(circle(r * .55, 6, k=.8), .020, .004, C('#6e3a30')); return fuse([metal(o, kind), i])
def on_waist(p, s, ang, z, out=.03, hang=None, bone='Hips', turn=0.0, up=(0, 0, 1)):
    """a stiff thing made with its face to -y, its nought where it is fastened, set round his waist at an angle (0 before, 90 his left, 180 behind)"""
    r = float(p.c.torso(ang, z)) + out; r = max(r, float(hang.r(ang, z)) + .008) if hang else r; return (at(s, (r * math.sin(rad(ang)), .012 - r * math.cos(rad(ang)), z), R(0, 0, ang) @ R(0, turn, 0)), bone)
def waist_pt(p, ang, z, out=.03): r = float(p.c.torso(ang, z)) + out; return V(r * math.sin(rad(ang)), .012 - r * math.cos(rad(ang)), z)
def apron(p, N, col='cream', w=(.30, .42), z0=1.02, z1=.40, ang=0, out=.030, bib=None, rimcol=None, m=6, n=7, tip=0.0, tie='', pocket=None, bibw=(.20, .24), bibtop=1.36, straps=True, end=0, rimw=None):
    """an apron over a skirt or over trousers (N: the skirt's net, or None); bib: with its breast piece and straps; rimw: the border's width in metres (without it a whole row and column)"""
    H = N.h if N is not None else Hang(p.c, [(1.02, .20, .135, .150), (.90, .220, .150, .185), (.60, .235, .165, .20), (.30, .25, .18, .21)], .036); f = flap(H, ang, z0, z1, list(w), out, m, n, tip=tip, end=end); o = []; lab = rimmed_(f) if rimcol else None
    if rimcol and rimw: f, lab = edged(f, rimw)
    q = f.skin(col, lab, [col, rimcol] if rimcol else None, hem=.010, fold=.35); o += q if isinstance(q, list) else [q]
    if bib:
        b = breast(p, bibw, z0 - .03, bibtop, out + .018, n=5, m=5); lb = rimmed_(b, top=True) if rimcol else None
        if rimcol and rimw: b, lb = edged(b, rimw, top=True)
        q = b.skin(col, lb, [col, rimcol] if rimcol else None, hem=None, fold=.0); o.append(q)
        if straps:
            for x in (1, -1): o.append(strip(p.over, [(x * bibw[1] * .42, -.10, bibtop - .02), (x * .092, -.055, 1.475), (x * .082, .04, 1.505), (x * .030, .115, 1.30), (-x * .06, .11, 1.10)], .026, out + .018, .006, rimcol or col, m=8))
    if tie: o.append(on_waist(p, bowknot(.070, tie), 180 + ang, z0, out + .030, N.h if N is not None else None))
    f.H = H; f.out = out; return o, f
def edged(N, w=.024, top=False, sides=True, foot=True):
    """the net with narrow rows and columns set in along its edges, and the labels (1: the border): a border w wide instead of a whole row"""
    P, W, F_ = N.P, N.W, N.fold; st = isinstance(W, str); A = None if N.ang is None else np.asarray(N.ang, float)
    def put_(ax, i, j, k):      # a new line between i and j, w from i
        nonlocal P, W, F_, A
        a, b = P.take(i, ax), P.take(j, ax); t = np.minimum(.6, w / np.maximum(np.linalg.norm(b - a, axis=1), 1e-6))[:, None]; P = np.insert(P, k, lerp(a, b, t), ax); F_ = np.insert(F_, k, lerp(F_.take(i, ax), F_.take(j, ax), t[:, 0]), ax)
        if not st: W = np.insert(W, k, lerp(W.take(i, ax + 1), W.take(j, ax + 1), t[None, :, 0]), ax + 1)
        if ax == 1 and A is not None and A.ndim == 1: A = np.insert(A, k, lerp(A[i], A[j], float(t.mean())))
    if sides: put_(1, 0, 1, 1); n = P.shape[1]; put_(1, n - 1, n - 2, n - 1)
    if top: put_(0, 0, 1, 1)
    if foot: m = P.shape[0]; put_(0, m - 1, m - 2, m - 1)
    M = Net(P, W, N.closed, N.up, A); M.fold = F_; M.__dict__.update({k: v for k, v in N.__dict__.items() if k not in M.__dict__ and k not in ('U', 'Z')}); l = np.zeros((M.m - 1, M.nc), int)
    if sides: l[:, 0] = l[:, -1] = 1
    if top: l[0] = 1
    if foot: l[-1] = 1
    return M, l
def rimmed_(N, top=False): l = np.zeros((N.m - 1, N.nc), int); l[:, 0] = l[:, -1] = 1; l[-1] = 1; return l
def breast(p, w, z0, z1, out=.030, n=5, m=5, back=False):
    """a net on his breast (or back), w wide below and above"""
    k = -1 if back else 1; Z = np.linspace(z1, z0, m); X = np.linspace(-1, 1, n); P = np.array([[(x * lerp(w[1], w[0], i / (m - 1)) / 2 * k, 0, z) for x in X] for i, z in enumerate(Z)]); o = P.reshape(-1, 3) + [0, .012, 0]; d = np.tile([0, -1.0 * k, 0], (len(o), 1)); r = p.over.ray(o, d, .02, .30); q = o + d * r[:, None]; g = p.over.grad(q); q = q + g * (out - .02); W = p.c.wear(o + d * (r - .02)[:, None]); N = Net(q.reshape(m, n, 3), W, False, False, None); N.up = bool((N.N * np.array([0, -k, 0])).sum() < 0); N._n = None; N.ang = None; return N
def bowknot(r=.07, col='red', tails=1.3):
    """a bow with two tails, its face to -y"""
    o = []
    for x in (1, -1):
        o.append(pipe([(0, 0, 0), (x * r * .55, -r * .30, r * .32), (x * r * 1.05, -r * .16, r * .10), (x * r * .62, 0, -r * .20), (0, .0, 0)], [r * .10, r * .24, r * .26, r * .22, r * .10], 5, 7, col, flat=.45, up=(0, -1, .2)))
        o.append(pipe([(0, 0, 0), (x * r * .30, -r * .12, -r * .6 * tails), (x * r * .50, -r * .05, -r * 1.2 * tails)], [r * .12, r * .20, r * .24], 4, 3, col, flat=.35, up=(0, -1, 0), ends=('flat', 'flat')))
    o.append(ball((0, -r * .10, 0), (r * .20, r * .18, r * .22), col, 6, 4)); return fuse(o)
def vest(p, col='leather', out=.026, z0=.93, x1=.165, gap=.050, tris=420, neck=1.50, rimcol=None, hem=.0):
    """a waistcoat open before (gap: half the opening), without sleeves"""
    def more(f, c): X, Y, Z = f.grid()[1:]; g = gap * (1 + .25 * ss(1.25, 1.46, Z)) + .05 * ss(z0 + .06, z0 - .01, Z); f.d = np.maximum(f.d, np.where(Y < .02, g - np.abs(X), -1)).astype(np.float32); arm = .112 - np.hypot(np.abs(X) - .235, Z - 1.400) * 1.0; f.d = np.maximum(f.d, arm).astype(np.float32)
    s, W = worn(p.c, body_(p.c, out, tris, z0, x1, neck, col, more, 0.0, 1)); return (s, W)
def round_(p, th, z, out):
    """a net round his ribs and waist: angles (columns) and heights (rows, falling; .88 to 1.27)"""
    T, Z = np.broadcast_arrays(np.asarray(th, float), np.asarray(z, float)); r = p.over.torso(T, Z); q = np.stack([r * np.sin(rad(T)), .012 - r * np.cos(rad(T)), Z], -1); d = np.stack([np.sin(rad(T)), -np.cos(rad(T)), 0 * T], -1); return q + d * (out[..., None] if isinstance(out, np.ndarray) else out), p.c.wear(q)
def bodice(p, col, z0=.985, z1=1.27, out=.024, rim=None, n=24, m=5, dip=.0):
    """a laced bodice's round, clean edges; dip: how much lower its upper edge is before"""
    th = np.arange(n) / n * 360; t = np.array([0, *([.10] if rim else []), *np.linspace(0, 1, m)[1:]])[:, None]; Z = (z1 - dip * np.maximum(0, np.cos(rad(th)))) * (1 - t) + z0 * t; P, W = round_(p, th[None], Z, out); N = Net(P, W, True, False, th); N.up = _in(N); lab = np.zeros((N.m - 1, n), int); lab[0] = 1 if rim else 0; q = N.skin(col, lab, [col, rim or col], fold=0); top_ = Net(np.stack([P[0] - unit((P[0] - V(0, .012, 0)) * [1, 1, 0]) * .020, P[0]]), np.stack([N.W[:, 0], N.W[:, 0]], 1), True, False, th); top_.up = bool(top_.N[..., 2].mean() < 0); top_._n = None; return [q, top_.skin(dusky(C(rim or col), .3), fold=0)]
def waistcoat(p, col, out=.032, z0=.89, gap=.045, z1=1.25, n=22, rim=None):
    """a waistcoat of clean pieces: round the waist, two fronts, a back, the shoulders"""
    Z = np.linspace(z1, z0, 6); R_ = p.over.torso(np.array(8.), Z) + out; g = np.degrees(np.arcsin(np.minimum(.9, gap / R_)))[:, None]; t = np.linspace(0, 1, n)[None]; T = g + (360 - 2 * g) * t; P, W = round_(p, T, Z[:, None], out); N = Net(P, W, False, False, None); N.up = bool((N.N * (P - V(0, .012, 0)) * [1, 1, 0]).sum() < 0); N._n = None; lab = np.zeros((5, n - 1), int); lab[-1] = 1 if rim else 0; o = [N.skin(col, lab, [col, rim or col], hem=.010, fold=0)]
    zz = np.linspace(1.465, z1 - .03, 5); w = np.interp(zz, [1.22, 1.32, 1.465], [.158, .128, .128]); X = np.stack([lerp(gap, w, u) for u in (0, .34, .67, 1)], 1); q = np.stack([X, 0 * X + .012, np.repeat(zz[:, None], 4, 1)], -1).reshape(-1, 3); d = np.tile([0, -1.0, 0], (len(q), 1)); e = q + d * p.over.ray(q, d, .0, .30)[:, None]; F_ = Net((e + unit(p.over.grad(e) + d * .4) * (out + .002)).reshape(5, 4, 3), p.c.wear(e), False, False, None); F_.up = bool(F_.N[..., 1].sum() > 0); F_._n = None; o.append(pair(F_.skin(col, fold=0))); bk = breast(p, (.315, .235), z1 - .03, 1.475, out + .002, 6, 5, True); o.append(bk.skin(col, fold=0))
    for x in (1, -1): o.append(strip(p.over, [(x * .088, -.085, 1.435), (x * .094, -.045, 1.478), (x * .092, .020, 1.500), (x * .085, .080, 1.470), (x * .078, .110, 1.420)], .078, out, .006, col, m=8))
    return [z for q in o for z in flat_(q)]
def under_vest(z0=.95, x=.13, gap=.062, z1=1.46): return lambda q: ~((q[:, 2] > z0) & (q[:, 2] < z1) & (np.abs(q[:, 0]) < x) & ((q[:, 1] > -.02) | (np.abs(q[:, 0]) > gap + .03)))
def coat(p, col, z1=.55, gap=16, out=.024, a=.30, tris=640, amp=.018, k=7, hemcol=None, lining=None, seed=3, n=30, z0=.99, neck=1.53, vneck=.10, hem=None):
    """a long coat: its upper part and tails open before by `gap` degrees each side"""
    b = top(p, col, out, z0=.95, vneck=vneck, neck=neck, tris=tris); pr = [(z, w * a / .345, f * a / .345, bk) for z, w, f, bk in flare(.345)]; H = Hang(p.c, pr, out + .016); T = [0, .18, .40, .66, .90, 1]; N = cone(p.c, H, z0 + .02, n, 6, k=k, amp=amp, seed=seed, a0=gap, a1=360 - gap, rows=T, z1=z1, hem=hem); lab = np.zeros((5, n - 1), int); cols = [col, hemcol or col]; lab[4] = 1 if hemcol else 0
    if hemcol: lab[:, 0] = lab[:, -1] = 1
    q = N.skin(col, lab, cols, hem=.012, fold=.6, lining=lining); return [b] + (q if isinstance(q, list) else [q]), N
def collar_(p, col, h=.05, w=(.100, .098), open_=24, flare_=.03, tilt=.012, z=1.495, n=18, lining=None):
    N = ruff(p.c, z, z + h, w, (w[0] + flare_, w[1] + flare_), n, 3, tilt, open_, .018); q = N.skin(col, lining=lining or hexc(dusky(C(col), .3)), hem=.008); return q if isinstance(q, list) else [q]
def mantle(p, col, front=-14, side=26, back=-24, n=28, m=5, k=7, amp=.012, seed=3, hem=None, hemcol=None, out=(.034, .054), behind=(.044, .072), ramp=None, top_=62, a0=0, a1=360):
    """a short cape over the shoulders; hem(angle): degrees added to its edge"""
    y = yoke(p.c, front, side, back, top_, out, behind, n=n, m=m if not hemcol else m + 1, k=k, amp=amp, seed=seed, hem=hem, rows=None if not hemcol else [*np.linspace(0, .86, m), 1], a0=a0, a1=a1); lab = None
    if hemcol: lab = np.zeros((y.m - 1, y.nc), int); lab[-1] = 1
    q = y.skin(col, lab, [col, hemcol] if hemcol else None, hem=.012, ramp=ramp, fold=.6); return (q if isinstance(q, list) else [q]), y
def cloak(p, col, z1=.32, w0=.38, w1=.80, n=11, m=7, k=4, amp=.020, seed=0, lining=None, hem=None, hemcol=None, skirt_=None, out=.055):
    T = None if not hemcol else [*np.linspace(0, .88, m), 1]; N = cape(p.c, 1.45, z1, w0, w1, n, m, .05, k, amp, seed, hem, T, out, skirt_); lab = None
    if hemcol: lab = np.zeros((N.m - 1, N.nc), int); lab[-1] = 1
    q = N.skin(col, lab, [col, hemcol] if hemcol else None, hem=.012, lining=lining or hexc(dusky(C(col), .45)), fold=.6); return q if isinstance(q, list) else [q]
def scarf(p, col, r=.034, z=1.500, stripes=None, tails=None, n=7, seed=1, wide=.106, side=-1, seg=14):
    """rolled round the neck; tails: how long its ends hang before"""
    a = np.linspace(0, TAU, 13)[:-1] + math.pi; P = [(wide * math.sin(t), .018 - (wide - .006) * math.cos(t), z - .022 * math.cos(t) + .008 * math.sin(t * 2 + seed)) for t in a]; P.append(P[0]); s = pipe(P, [r * (1 + .15 * math.sin(i * 1.7 + seed)) for i in range(13)], n, seg, col, flat=1.15, ends=(None, None)); o = [(s, 'Spine2')]
    if stripes: dye(s, stripes, ss(.1, .3, np.sin(np.arctan2(s.p[:, 0], .018 - s.p[:, 1]) * 9)))
    if tails:
        for i, (l, x) in enumerate(((tails, side * .045), (tails * .7, side * .075))):
            N = breast_tail(p, x, 1.47, l, r * 1.9, .045 + .012 * i); q = N.skin(col, hem=.010, fold=.3); q = q if isinstance(q, list) else [q]
            if stripes: [dye(z_[0], stripes, ss(.1, .3, np.sin(z_[0].p[:, 2] * 75))) for z_ in q]
            o += q
    return o
def breast_tail(p, x, z, l, w, out, m=5): N = breast(p, (w * 1.15, w), z - l, z, out, 3, m); N2 = N; N.P = N.P + 0; c = V(x, 0, 0); q = N.P.reshape(-1, 3).copy(); o = np.stack([q[:, 0] + x, q[:, 0] * 0 + .012, q[:, 2]], 1); d = np.tile([0, -1.0, 0], (len(o), 1)); r = p.over.ray(o, d, .02, .30); e = o + d * r[:, None]; N.P = (e + p.over.grad(e) * (out - .02)).reshape(N.P.shape); N.W = p.c.wear(o + d * (r - .02)[:, None]).reshape(-1, N.m, N.n); N._n = None; N.up = False; N.up = bool((N.N[..., 1]).sum() > 0); N._n = None; return N
def back_pt(p, x, z, out=.06): d = float(p.c.torso(180.0, min(max(z, .95), 1.30))); return V(x, .012 + max(d, .125) + out, z)
def on_chest(p, s, x=0.0, z=1.28, out=.020, back=False, bone=None):
    """a stiff thing with its face to -y set on his breast (or back), following how the body slopes there"""
    k = 1 if back else -1; o = np.array([[x, .012, z]]); r = p.over.ray(o, np.array([[0, 1.0 * k, 0]]), .012, .3)[0]; q = o + [0, k * r, 0]; g = p.over.grad(q)[0]; g = unit(g * [1, 1, .5] + V(0, k * .5, 0)); zc = unit(V(0, 0, 1) - g * g[2]); M = np.stack([np.cross(-g, zc), -g, zc], 1); s = at(s, q[0] + g * (out - .012), M); return (s, bone or np.repeat(p.c.wear(q), len(s.p), 1))
def slung(p, a, b, w=.030, col='leather', out=.030, m=9):
    """a strap over the shoulder a side (1 his left) down to the other hip: before and behind"""
    x = a; o = []
    for sg, y in ((1, -.11), (-1, .11)): o.append(strip(p.over, [(x * .105, .02, 1.495), (x * .085, y * .75, 1.42), (x * .015, y * 1.1, 1.25), (-x * .10, y * .95, 1.08), (-x * .165, y * .3, 1.00)], w, out, .007, col, m=m))
    return o
def buttons(p, col='gold', zs=(1.36, 1.28, 1.20, 1.12), x=0.0, r=.012, out=.022, kind='gold'):
    o = []
    for z in zs: q = p.over.ray(np.array([[x, .012, z]]), np.array([[0, -1.0, 0]]), .01, .3)[0]; b = ball((x, .012 - q - out + .006, z), (r, r * .7, r), col, 6, 4); kind and metal(b, kind); o.append((b, p.c.wear(np.repeat([[x, .012 - q + .01, z]], len(b.p), 0))))
    return o
def in_hand(p, s, side='Left', way='hang'):
    """a thing in the fist. hang: made hanging from the nought down -z, its face to -y: it hangs so when the arm hangs; grip: made as weapons are (z its length)"""
    x = 1 if side == 'Left' else -1; g = B.GRIP[side]
    if way == 'hang': return (at(s, g + V(x * .012, 0, 0), R(0, -90 * x, 0)), side + 'Hand')
    return (p.m.hold(s, side), side + 'Hand')
if __name__ == '__main__': print(__doc__)
