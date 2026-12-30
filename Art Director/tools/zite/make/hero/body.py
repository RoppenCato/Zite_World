"""The hero's body, for the hero and for all who make what is worn on it (armour, clothes, capes). In any script run by bl.py:
    import sys; sys.path.insert(0, 'C:/dev/Zite World/Art Director/tools/zite/make/hero')
    from zw import *; from rig import *; from man import *; import body as B
    m = B.hero('m')  or  B.hero('f')        the rig both share: Man() as it is, large hands (m.hold, m.hand know), and the bones that hang: braidA braidB hairA hairB, capeL1..3 capeM1..3 capeR1..3
    s, W = B.flesh('m')                     the bare body, neck to feet with half fists: a Skin (skin's own paint, not yet finish()ed) and its weights [bones, corners] for r.add. A copy: do with it what you like
    f = B.field('m')                        the same as a Field (voxel 7.5 mm): f.d is how far each point lies outside the skin, metres. Make your forms melt with it, or cut by it
    k = B.shell('m', .012, 1200, keep)      a second skin .012 m outside the body, 1200 triangles, only where keep(X, Y, Z) > 0 (metres inside your part's edge: an array by broadcasting). A garment, a plate's under side, a boot:
                                            B.shell('m', .014, 700, lambda X, Y, Z: Z - .90)  all above the hips.   out may be a function of X, Y, Z too (folds)
    W = B.wear(m, k)                        weights for what is worn close: each corner takes them from the body's skin beneath, so nothing goes through. Loose cloth: m.wear(k)
    B.ring('m', 'LeftArm', .5)              how wide the body is there: {'at': middle, 'a': half its width, 'b': half its depth, 'r': mean, 'girth': round it}, metres; t 0 the bone's joint, 1 its end. Bones: Hips Spine Spine1 Spine2 Neck LeftArm LeftForeArm LeftUpLeg LeftLeg
    B.HEAD                                  the head's measures, the same for every face (jaws differ below the ears): what a helmet must go over
    B.GRIP['Right']                         the middle of the fist, where a grip lies (m.hold does it by itself)
Both stand arms straight out, palms down, z up, front -y, left +x. She is modelled at his height; the game makes her .95."""
import os, sys
_H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(_H)))
from zw import *
from rig import *
from man import *
BASE = '#f7dcc9'      # the skin's own colour: the palest there is. The game multiplies it
WARM = '#f2a78f'; SHADE = '#d9a3a0'
VOX = .0075
# braid, hair and cape: (parent, where it turns, where it ends)
HANG = {'braidA': ('Head', (0, .135, 1.72), (0, .13, 1.60)), 'braidB': ('braidA', (0, .13, 1.60), (0, .145, 1.48)), 'hairA': ('Head', (0, .10, 1.655), (0, .115, 1.56)), 'hairB': ('hairA', (0, .115, 1.56), (0, .125, 1.46))}
_cape = [(.17, .15, 1.34), (.187, .185, 1.06), (.207, .215, .79), (.215, .235, .52)]
for _s, _k in (('L', 1), ('M', 0), ('R', -1)):
    for _i in range(3): HANG['cape%s%d' % (_s, _i + 1)] = ('Spine2' if _i == 0 else 'cape%s%d' % (_s, _i), tuple(np.array(_cape[_i]) * [_k, 1, 1]), tuple(np.array(_cape[_i + 1]) * [_k, 1, 1]))
HEAD = dict(middle=(0, .010, 1.700), skull=(.090, .110, .128), with_hair=(.118, .138, .158), chin=1.545, crown=1.828, eyes=1.672, ears=(.092, .022, 1.662), neck=.060)
BIG = 1.18
GRIP = {'Left': V(.728 + .092 * BIG, .02 - .016 * BIG, 1.417 - .033 * BIG), 'Right': V(-.728 - .092 * BIG, .02 - .016 * BIG, 1.417 - .033 * BIG)}
def hero(sex='m'):
    m = Man(); m.big = BIG; m.sex = sex
    for n, (par, a, b) in HANG.items():
        m.bone(n, par, a); m.tip[n] = np.array(b, float)      # no skin by itself (noskin): what hangs says so with m.share or hang()
        y = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float) @ unit(V(*b) - V(*a)); x = unit(V(1, 0, 0) - y * y[0]); m.axes[n] = np.stack([x, y, np.cross(x, y)], 1)      # y runs along the bone: so the game swings it (hang.gd)
    return m
def hang(m, p, names_, top=None, soft=.05):
    """weights down a chain that hangs (['braidA', 'braidB'] or a cape's), what is above it to `top` (its parent)"""
    p = p.p if isinstance(p, Skin) else np.asarray(p, float); W = np.zeros((len(m.order), len(p))); left = np.ones(len(p)); N = list(names_); top = top or m.bones[N[0]][0]
    for n in reversed(N): z = m.head[n][2]; t = ss(z + soft, z - soft, p[:, 2]) * left; W[m.ix(n)] = t; left = left - t
    W[m.ix(top)] += left; return W
def _hand(f, J, x, k):
    """a half fist with a hole in it for a grip, its thumb over the fingers"""
    s = 'Left' if x > 0 else 'Right'; O = J[s + 'Hand']; Q = lambda a, b, c: O + np.array([a * x, b, c]) * k
    f.limb(Q(-.04, 0, 0), Q(.02, 0, .002), .0335 * k, .036 * k, .02 * k, flat=.86); f.ell(Q(.052, .002, .000), np.array([.050, .046, .027]) * k, .025 * k)
    for i, (y, l, r) in enumerate(((-.036, .95, .0168), (-.0125, 1.05, .0174), (.011, 1.0, .0168), (.0335, .86, .0150))):
        f.chain([Q(.080, y, .006), Q(.080 + .040 * l, y * .97, -.004), Q(.080 + .044 * l, y * .93, -.040), Q(.088, y * .90, -.060)], [r * k * 1.04, r * k * 1.06, r * .98 * k, r * .88 * k], .0045 * k)
    f.chain([Q(.020, -.034, -.006), Q(.050, -.060, -.022), Q(.084, -.054, -.048), Q(.104, -.036, -.056)], [.021 * k, .0190 * k, .0170 * k, .0145 * k], .010 * k)
def fist(sex='m', side='Left', tris=470, k=1.0):
    """the fine hand, a skin of its own that begins inside the wrist"""
    x = 1 if side == 'Left' else -1; k = k * BIG * (1 if sex == 'm' else .94); O = hero(sex).J[side + 'Hand']; Q = lambda a, b, c: O + np.array([a * x, b, c]) * k; f = Field(O + np.array([-.075 if x > 0 else -.15, -.10, -.10]) * k, O + np.array([.15 if x > 0 else .075, .075, .06]) * k, .0036); FN = ((-.0375, .97, .0150), (-.0125, 1.06, .0156), (.0120, 1.0, .0150), (.0350, .86, .0134)); w = 1.0 if sex == 'm' else .90
    for y, l, r in FN: f.chain([Q(.074, y * w, .007), Q(.080 + .038 * l, y * w * .98, -.002), Q(.080 + .044 * l, y * w * .96, -.036), Q(.092, y * w * .95, -.058), Q(.074, y * w * .92, -.054)], [r * k * w, r * k * 1.08 * w, r * k * 1.02 * w, r * .94 * k * w, r * .80 * k * w], .003)
    f.ell(Q(.050, .000, -.001), np.array([.050, .045 * w, .0265 * w]) * k, .012 * k); f.limb(Q(-.06, 0, 0), Q(.02, 0, .001), .0300 * k * w, .0320 * k * w, .022 * k); f.ell(Q(.026, -.026, -.010), np.array([.032, .022, .022]) * k * w, .014 * k)
    f.chain([Q(.022, -.036, -.010), Q(.052, -.062 * w, -.022), Q(.086, -.060 * w, -.044), Q(.112, -.040 * w, -.052)], [.0200 * k * w, .0180 * k * w, .0165 * k * w, .0135 * k * w], .006 * k)
    s = f.mesh(tris); s.relax(1, .25); s.paint(C(BASE)); q = (s.p - O) * [x, 1, 1] / k; W_ = lambda v, a, b: ss(a, b, v)
    dye(s, WARM, .55 * np.exp(-((q[:, 0] - .112) ** 2 / .0006 + (q[:, 2] - .008) ** 2 / .0005)) + .38 * W_(q[:, 0], .075, .115)); gap = np.zeros(len(s.p))
    for a, b in zip(FN, FN[1:]): gap = np.maximum(gap, np.exp(-((q[:, 1] - (a[0] + b[0]) / 2 * w) / .0042) ** 2) * ss(.070, .090, q[:, 0]))
    dye(s, '#b8767c', gap * .75); return s
def _foot(f, J, x, k, wide=1.0):
    s = 'Left' if x > 0 else 'Right'; O = J[s + 'Foot']; z = -O[2] / k; Q = lambda a, b, c: O + np.array([a * x, b, c]) * k
    f.ell(Q(0, .034, z + .036), np.array([.034 * wide, .042, .040]) * k, .03 * k); f.chain([Q(0, .005, -.01), Q(.004, -.055, z + .046), Q(.010, -.105, z + .030)], [.036 * k, .034 * k * wide, .029 * k * wide], .03 * k); f.ell(Q(.012, -.095, z + .024), np.array([.044 * wide, .045, .024]) * k, .03 * k)
    for a, b, r in ((-.016, -.156, .0185), (.008, -.158, .0140), (.026, -.150, .0130), (.041, -.138, .0120), (.053, -.123, .0110)): f.limb(Q(.008 + (a - .008) * .8, -.112, z + .022), Q(a * wide, b, z + r * .95), r * 1.0 * k, r * k, .006 * k)
_F = {}
def field(sex='m', hands=True):
    key = (sex, hands)
    if key in _F: q = Field.__new__(Field); q.__dict__ = {**_F[key].__dict__, 'd': _F[key].d.copy()}; return q
    J = hero(sex).J; f = Field((-.96, -.30, -.03), (.96, .24, 1.68), VOX); M = sex == 'm'; E = f.ell
    if M:
        E((0, .010, .970), (.146, .102, .112)); E((0, .000, 1.095), (.138, .097, .130), .06); E((0, .008, 1.265), (.162, .114, .170), .06); E((0, .014, 1.385), (.182, .096, .095), .06)
        for x in (1, -1):
            s = 'Left' if x > 0 else 'Right'; A, B_, H = J[s + 'Arm'], J[s + 'ForeArm'], J[s + 'Hand']; U, K, F_ = J[s + 'UpLeg'], J[s + 'Leg'], J[s + 'Foot']
            E((x * .088, -.066, 1.368), (.104, .050, .058), .024, R(0, x * -14, 0)); E((x * .138, .030, 1.305), (.066, .082, .125), .05); E((x * .070, .068, 1.37), (.080, .050, .105), .04)      # breast, the broad of the back
            f.chain([(x * .022, .022, 1.560), (x * .075, .026, 1.510), (x * .175, .022, 1.478)], [.040, .052, .048], .035); E(A + V(x * .030, 0, .016), (.096, .084, .086), .036)      # neck to shoulder
            f.chain([A + V(0, 0, .010), lerp(A, B_, .5) + V(0, 0, .003), B_], [.066, .056, .045], .02); E(lerp(A, B_, .52) + V(0, -.016, .006), (.088, .042, .046), .02); E(lerp(A, B_, .46) + V(0, .018, -.006), (.100, .040, .044), .02); E(B_ + V(0, .014, 0), (.036, .034, .036), .02)
            f.chain([B_, lerp(B_, H, .30), lerp(B_, H, .72), H - V(x * .01, 0, 0)], [.045, .058, .043, .0375], .02, flat=.94)
            f.chain([U + V(x * .002, .000, -.02), lerp(U, K, .30) + V(x * .006, -.006, 0), lerp(U, K, .75), K], [.090, .094, .071, .060], .045); E(lerp(U, K, .55) + V(-x * .020, -.030, -.05), (.052, .046, .120), .03); E(lerp(U, K, .42) + V(x * .026, -.026, 0), (.055, .055, .150), .03); E((x * .066, .054, .925), (.078, .070, .086), .035)      # thigh, seat
            E(K + V(0, -.030, .004), (.040, .036, .046), .02); f.chain([K, lerp(K, F_, .30) + V(0, .010, 0), lerp(K, F_, .72), F_ + V(0, .004, .03)], [.057, .060, .043, .038], .025); E(lerp(K, F_, .30) + V(x * .012, .030, 0), (.044, .042, .090), .02); E(lerp(K, F_, .33) + V(-x * .018, .028, -.02), (.038, .038, .085), .02)
            hands and _hand(f, J, x, BIG); _foot(f, J, x, BIG, 1.0)
        f.limb((0, .018, 1.47), (0, .010, 1.63), .067, .063, .035)
        f.push(lambda X, Y, Z: -.0055 * np.exp(-(X / .010) ** 2) * ss(-.03, -.07, Y) * ss(1.02, 1.08, Z) * ss(1.40, 1.36, Z) - .0050 * (np.exp(-((Z - 1.095) / .009) ** 2) + np.exp(-((Z - 1.160) / .009) ** 2) + np.exp(-((Z - 1.030) / .009) ** 2)) * ss(-.05, -.08, Y) * ss(.078, .058, np.abs(X)) - .006 * np.exp(-(X / .014) ** 2) * ss(.05, .09, Y) * ss(1.0, 1.06, Z) * ss(1.46, 1.38, Z), (-.2, -.3, .95), (.2, .24, 1.5))      # belly's furrows, the spine
        f.push(lambda X, Y, Z: .0050 * np.exp(-((Z - 1.440 - .16 * np.abs(X)) / .009) ** 2) * ss(.015, .035, np.abs(X)) * ss(.17, .12, np.abs(X)) * ss(-.02, -.05, Y) - .004 * np.exp(-(X / .012) ** 2) * ss(-.03, -.07, Y) * ss(1.30, 1.34, Z) * ss(1.43, 1.40, Z), (-.2, -.3, 1.25), (.2, .24, 1.55))      # collar bones
    else:
        E((0, .014, .955), (.150, .106, .112), .0); E((0, .004, 1.105), (.104, .080, .125), .07); E((0, .010, 1.265), (.136, .100, .150), .05); E((0, .016, 1.385), (.156, .080, .085), .05)
        for x in (1, -1):
            s = 'Left' if x > 0 else 'Right'; A, B_, H = J[s + 'Arm'], J[s + 'ForeArm'], J[s + 'Hand']; U, K, F_ = J[s + 'UpLeg'], J[s + 'Leg'], J[s + 'Foot']
            E((x * .062, -.068, 1.312), (.068, .056, .064), .028); E((x * .106, .026, 1.30), (.052, .064, .110), .05); E((x * .060, .056, 1.36), (.066, .040, .095), .04)
            f.chain([(x * .016, .020, 1.560), (x * .070, .022, 1.495), (x * .170, .020, 1.466)], [.028, .033, .034], .030); E(A + V(x * .018, 0, .008), (.074, .062, .064), .032)
            f.chain([A + V(0, 0, .006), lerp(A, B_, .5), B_], [.051, .044, .036], .02); E(lerp(A, B_, .52) + V(0, -.010, .004), (.085, .033, .037), .02); E(lerp(A, B_, .46) + V(0, .012, -.006), (.090, .033, .036), .02); E(B_ + V(0, .012, 0), (.030, .028, .030), .02)
            f.chain([B_, lerp(B_, H, .30), lerp(B_, H, .72), H - V(x * .01, 0, 0)], [.037, .046, .035, .0320], .02, flat=.94)
            f.chain([U + V(x * .010, .002, -.03), lerp(U, K, .30) + V(x * .008, -.004, 0), lerp(U, K, .75), K], [.099, .095, .068, .055], .055); E(lerp(U, K, .42) + V(x * .026, -.020, 0), (.052, .052, .150), .03); E((x * .070, .066, .930), (.084, .074, .090), .035)
            E(K + V(0, -.026, .004), (.034, .031, .040), .02); f.chain([K, lerp(K, F_, .30) + V(0, .010, 0), lerp(K, F_, .72), F_ + V(0, .004, .03)], [.051, .054, .037, .033], .025); E(lerp(K, F_, .30) + V(x * .008, .028, 0), (.040, .038, .088), .02); E(lerp(K, F_, .33) + V(-x * .014, .026, -.02), (.034, .035, .082), .02)
            hands and _hand(f, J, x, BIG * .94); _foot(f, J, x, BIG * .95, .90)
        f.limb((0, .018, 1.47), (0, .010, 1.63), .050, .047, .030)
        f.push(lambda X, Y, Z: -.004 * np.exp(-(X / .010) ** 2) * ss(-.03, -.06, Y) * ss(1.02, 1.08, Z) * ss(1.24, 1.18, Z) - .005 * np.exp(-(X / .013) ** 2) * ss(.04, .08, Y) * ss(1.0, 1.06, Z) * ss(1.46, 1.38, Z), (-.2, -.3, .95), (.2, .24, 1.5))
        f.push(lambda X, Y, Z: .0045 * np.exp(-((Z - 1.440 - .14 * np.abs(X)) / .008) ** 2) * ss(.015, .035, np.abs(X)) * ss(.16, .11, np.abs(X)) * ss(-.01, -.04, Y), (-.2, -.3, 1.25), (.2, .24, 1.55))
    f.halve(2, .002, 1); f.smooth(1); _F[key] = f; return field(sex, hands)
def thinned(f, tris, spots_):
    """a field's skin with its triangles laid where they are wanted: spots_ [(middle, within r1, fading to r2, how many times larger they count)]. The skin is swollen there, thinned, and drawn back"""
    s = f.mesh(0); G = []
    for c, r1, r2, k in spots_:
        c = np.asarray(c, float); r = np.linspace(0, 3, 6001); g = 1 + (k - 1) * ss(r2, r1, r); q = np.concatenate([[0], np.cumsum((g[1:] + g[:-1]) / 2 * np.diff(r))]); G.append((c, r, q)); d = s.p - c; l = np.linalg.norm(d, axis=1); s.p = c + d * (np.interp(l, r, q) / np.maximum(l, 1e-9))[:, None]
    s.p = np.round(s.p, 7); s = s.thin(tris)
    for c, r, q in G[::-1]: d = s.p - c; l = np.linalg.norm(d, axis=1); s.p = c + d * (np.interp(l, q, r) / np.maximum(l, 1e-9))[:, None]
    s.n = None; return s
TRIS = {'m': 4200, 'f': 4000}
def _where(J): return [(J['LeftToeBase'] + V(0, -.02, .02), .07, .18, 1.6), (J['RightToeBase'] + V(0, -.02, .02), .07, .18, 1.6), ((0, -.05, 1.34), .12, .30, 1.15)]
def _paint(s, sex):
    q = s.p; X = np.abs(q[:, 0]); J = hero(sex).J; s.paint(C(BASE)); near = lambda c, r: np.exp(-((q * [1, 1, 1] - np.asarray(c)) ** 2).sum(1) / (r * r)); two = lambda c, r: near(c, r) + near(np.asarray(c) * [-1, 1, 1], r)
    k = BIG; O = J['LeftHand']; warm = .15 * ss(O[0] - .04, O[0], X) + .35 * two(J['LeftForeArm'] + V(0, .035, 0), .055) + .45 * two(J['LeftLeg'] + V(0, -.05, 0), .065) + .55 * ss(.055, .02, q[:, 2]) * ss(-.09, -.15, q[:, 1]) + .25 * ss(.12, .04, q[:, 2]) + .20 * two(J['LeftArm'] + V(.04, 0, .05), .09) + .22 * two((.07, -.10, 1.42), .10); dye(s, WARM, np.clip(warm, 0, .75))
    if sex == 'm': dye(s, WARM, .10 * ss(1.0, 1.3, q[:, 2]))
    dye(s, SHADE, .35 * two((.050, -.02, .90), .05)); return s
_S = {}
def flesh(sex='m', fresh=False):
    """(Skin, weights): the same every time (kept in work/hero/, made again when this file is younger)"""
    c = os.path.join(_H, '..', '..', '..', '..', 'work', 'hero', 'flesh_%s.npz' % sex); os.makedirs(os.path.dirname(c), exist_ok=True)
    if not fresh and os.path.exists(c) and os.path.getmtime(c) > os.path.getmtime(__file__): z = np.load(c); s = Skin(z['p'], z['f']); W = z['W']; s.c = z['c']; n = int(z['n'])
    else:
        m = hero(sex); s = thinned(field(sex, False), TRIS[sex], _where(m.J)); s.relax(1, .25); n = len(s.p); H = [fist(sex, sd) for sd in ('Left', 'Right')]; s = join([s, *H]); W = m.smooth(s, m.weigh(s.p, None, .018), 3); q = s.p
        for sd, k in (('Left', 1), ('Right', -1)):      # hands and feet: whole on their bones beyond the joint
            t = ss(.006, .040, q[:, 0] * k - .728); H = np.zeros(len(m.order)); H[m.ix(sd + 'Hand')] = 1; W = W * (1 - t) + H[:, None] * t
        tmp = c + '.%d.npz' % os.getpid(); np.savez_compressed(tmp, p=s.p, f=s.f, W=W, c=s.c, n=n); os.replace(tmp, c)
    s.n = None; h = s.c[n:].copy(); _paint(s, sex); s.c[n:] = h; return s, W
def shell(sex, out, tris, keep=None, col='linen', vox=None, more=None):
    f = field(sex); g = f.grid()
    f.d = (f.d - (out(*g[1:]) if callable(out) else out)).astype(np.float32)
    if more: more(f)
    if keep is not None: f.d = np.maximum(f.d, -np.broadcast_to(np.asarray(keep(*g[1:]), np.float32), f.d.shape))
    s = f.mesh(tris); s.relax(1, .3); return paint_(s, col)
def wear(m, k, near=4):
    """weights from the body beneath, the mean of the `near` corners that lie nearest"""
    s, W = flesh(m.sex); p = k.p if isinstance(k, Skin) else np.asarray(k, float); o = np.zeros((len(m.order), len(p)))
    for i in range(0, len(p), 512): d = ((p[i:i + 512, None] - s.p[None]) ** 2).sum(2); j = np.argpartition(d, near, 1)[:, :near]; w = 1 / (np.take_along_axis(d, j, 1) + 1e-6); w /= w.sum(1, keepdims=True); o[:, i:i + 512] = (W[:, j] * w[None]).sum(2)
    return m.smooth(k, o, 2) if isinstance(k, Skin) else o
def ring(sex, bone, t=.5):
    m = hero(sex); s, _ = flesh(sex); a, b = m.head[bone], m.tip[bone]; d = unit(b - a); c = lerp(a, b, t); arm = abs(d[0]) > .7
    d = V(np.sign(d[0]), 0, 0) if arm else V(0, 0, 1) if abs(d[2]) > .7 else d; h = (s.p - c) @ d; T = s.f; P = []
    for i, j in ((0, 1), (1, 2), (2, 0)):
        u, v = T[:, i], T[:, j]; x = h[u] * h[v] < 0; u, v = u[x], v[x]; w = h[u] / (h[u] - h[v]); P.append(s.p[u] + (s.p[v] - s.p[u]) * w[:, None])
    P = np.concatenate(P); P = P[np.linalg.norm(P - c, axis=1) < .24]
    if side_(bone): P = P[P[:, 0] * side_(bone) > 0]
    elif bone in ('Spine2', 'Neck'): P = P[np.abs(P[:, 0]) < .21]
    if not len(P): raise ValueError('nothing of %s at %.2f' % (bone, t))
    X, Y = (P[:, 1], P[:, 2]) if arm else (P[:, 0], P[:, 1]); mid = (V(c[0], (X.min() + X.max()) / 2, (Y.min() + Y.max()) / 2) if arm else V((X.min() + X.max()) / 2, (Y.min() + Y.max()) / 2, c[2])); A, B_ = np.ptp(X) / 2, np.ptp(Y) / 2; e = ((A - B_) / (A + B_)) ** 2
    return dict(at=np.round(mid, 3).tolist(), a=round(float(A), 4), b=round(float(B_), 4), r=round(float((A + B_) / 2), 4), girth=round(float(math.pi * (A + B_) * (1 + 3 * e / (10 + math.sqrt(4 - 3 * e)))), 3))
PLACES = {'hip': ('Hips', -.25), 'waist': ('Spine', .40), 'ribs': ('Spine1', .6), 'chest': ('Spine2', .15), 'neck': ('Neck', .85), 'thigh, top': ('LeftUpLeg', .22), 'thigh': ('LeftUpLeg', .5), 'knee': ('LeftLeg', 0), 'calf': ('LeftLeg', .3), 'ankle': ('LeftLeg', .88), 'upper arm': ('LeftArm', .5), 'elbow': ('LeftForeArm', 0), 'forearm': ('LeftForeArm', .28), 'wrist': ('LeftForeArm', .93)}
def measures():
    for sex in 'mf': print(sex, '\n'.join('  %-11s %-12s %.2f   a %.3f  b %.3f  girth %.3f   middle %s' % (n, b, t, *(lambda q: (q['a'], q['b'], q['girth'], q['at']))(ring(sex, b, t))) for n, (b, t) in PLACES.items()))
