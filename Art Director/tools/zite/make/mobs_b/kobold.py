"""The kobolds of the Copperdig Mines: small cave folk with a hound's long nose, hanging ears, eyes for the dark and a rat's tail that carries a candle. What the two of them share.
    k = Kobold(...); k.Z(x, y, z) a place about the head; k.head(...) k.ears(...) k.tail() k.body(...) k.limbs(); k.parts; k.flame(name, at, size)
    candle(h, r, seed) wax with its drips, foot at the nought;  k.life(...) the `also` of every movement: tail, ears, jaw, flames that stand upright"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zw import *; from rig import *; from man import *; from many import where; from aid import *
WAX, WAX2, FL, FL2 = '#ffe9b4', '#ffc65a', '#ffb02e', '#fff6c4'
S_ = lambda u, a=0: math.sin(TAU * (u + a))
def candle(h=.10, r=.026, seed=0, col=WAX, tris=150, drips=4, puddle=1.0, lean=(0, 0)):
    """a burnt candle: a rim eaten on one side, drips down its sides, a puddle at its foot"""
    g = rng(seed); f = Field((-r * 2.8, -r * 2.8, -h * .5), (r * 2.8, r * 2.8, h * 1.25), max(r * .22, .0045)); T = V(lean[0], lean[1], h); f.chain([V(0, 0, 0), lerp(V(0, 0, 0), T, .5) + V(.12, -.08, 0) * r, T], [r * 1.12, r, r * .94], r * .3)
    if puddle: f.ell((0, 0, 0), (r * 1.7 * puddle, r * 1.6 * puddle, r * .55), r * .6)
    for i in range(drips): a = TAU * (i + g.uniform(-.25, .25)) / drips; d = V(math.cos(a), math.sin(a), 0) * r * .95; e = g.uniform(.10, .60); f.limb(T + d, T * e + d * 1.12, r * .26, r * .36, r * .22)
    f.ell(T + V(0, 0, r * .45), (r * .62, r * .62, r * .5), r * .2, cut=True); s = blob(f, tris, col); t = s.p[:, 2] / h; dye(s, WAX2, ss(.45, 1.05, t) * .55); s.a[:] = 1 - ss(.55, 1.0, t) * .45; return s
def flame_(h=.09, n=8):
    """a flame, its foot at the nought: a drop, white at the heart of its foot"""
    s = turn([(.001, 0), (.24 * h, .13 * h), (.29 * h, .30 * h), (.21 * h, .56 * h), (.09 * h, .82 * h), (.0, 1.08 * h)], n, FL); z = s.p[:, 2] / h; s.p[:, 0] += .05 * h * np.sin(z * 3.4); dye(s, FL2, ss(.62, .15, z) * .95); dye(s, '#ff7a2a', ss(.70, 1.05, z) * .8); s.a[:] = .04; return s
def hang(s, at_, d, face):
    """a leaf-like thing (made along -y, its upper side +z) hung at a place, pointing to d, its upper side to `face`"""
    y = -unit(d); z = np.asarray(face, float); z = unit(z - y * (z @ y)); return at(s, at_, np.stack([np.cross(y, z), y, z], 1))
class Kobold:
    def __init__(k, S=.78, FUR='#d08a44', CREAM='#ffe4b4', DARK='#8f4a52', **kw):
        k.m = m = Man(**{**dict(S=S, leg=.66, torso=.98, arm=1.14, fore=1.20, shoulder=.86, hip=1.18, neck=.75, head=1.6, thick=1.12, hand=1.55), **kw}); k.S, k.J, k.HD = S, m.J, m.J['Head']; k.FUR, k.CREAM, k.DARK = FUR, CREAM, DARK; k.parts = []; k.fl = {}; Z = k.Z
        m.bone('jaw', 'Head', Z(0, -.02, .035), Z(0, -.22, .02), .03); m.pair('ear', 'Head', Z(.105, .035, .205), Z(.215, .02, .08), .025)
        H = m.J['Hips']; k.T = [H + V(*q) for q in ((0, .105, .015), (0, .235, -.075), (0, .390, -.110), (0, .530, -.030), (0, .590, .110))]
        for i in range(4): m.bone('tail%d' % (i + 1), 'Hips' if i == 0 else 'tail%d' % i, k.T[i], k.T[i + 1], .03)
    def Z(k, x, y, z): return k.HD + V(x, y, z)
    def flame(k, name, parent, at_, h=.09): k.m.bone(name, parent, at_, np.asarray(at_) + V(0, 0, h), .01); k.fl[name] = (parent, h, np.asarray(at_, float))
    def flames(k): return [(at(flame_(h), at_), n) for n, (_, h, at_) in k.fl.items()]
    # ------------------------------------------------ flesh
    def head(k, tris=1150, snout=1.0, thin=1.0, grin=.2, iris='turquoise', lids_=(.12, .42), er=.044, teeth=True, nose='#ff7f9a', grey=0.0, brow=True):
        Z, HD = k.Z, k.HD; yy = lambda y: -.06 + (y + .06) * snout; f = Field(HD - .30, HD + V(.24, .24, .36), .0088); f.limb(k.J['Neck'] + V(0, .02, 0), Z(0, .03, .08), .062, .070, .04); f.ell(Z(0, .025, .135), (.128 * thin, .135, .118), .04); f.chain([Z(0, -.05, .120), Z(0, yy(-.165), .098), Z(0, yy(-.262), .078), Z(0, yy(-.318), .072)], [.082 * thin, .058, .043, .033], .035)
        for x in (1, -1): f.ell(Z(.075 * x * thin, -.050, .080), (.052, .062, .048), .03); f.ell(Z(.030 * x, yy(-.250), .064), (.026, .045, .026), .02); f.limb(Z(.022 * x, -.105, .205), Z(.105 * x * thin, -.070, .232), .020, .018, .02); f.ell(Z(.070 * x, -.108, .172), (.042, .036, .038), .014, cut=True)
        f.halve(2, HD[2] - .06, 1); f.limb(Z(0, yy(-.30), .030), Z(0, -.06, .022), .026, .052, .014, cut=True); s = blob(f, tris, k.FUR); q = s.p - HD
        dye(s, k.CREAM, ss(.115, .070, q[:, 2] + .10 * ss(-.05, .05, q[:, 1])) * ss(.05, -.05, q[:, 1]) * .95); dye(s, k.CREAM, np.exp(-((np.abs(q[:, 0]) - .058) ** 2 + (q[:, 2] - .222) ** 2) / .00055) * ss(0, -.05, q[:, 1]) * .8); dye(s, k.DARK, np.exp(-((np.abs(q[:, 0]) - .070) ** 2 + (q[:, 2] - .172) ** 2) / .0011) * ss(-.03, -.08, q[:, 1]) * .55); dye(s, k.DARK, np.exp(-(q[:, 0] / .020) ** 2) * ss(.105, .150, q[:, 2]) * ss(.12, .0, q[:, 1]) * .55); dye(s, k.DARK, ss(.02, .12, q[:, 1]) * .35); dye(s, '#ff9a8a', np.exp(-((np.abs(q[:, 0]) - .085) ** 2 + (q[:, 1] + .085) ** 2 + (q[:, 2] - .085) ** 2) / .0009) * .6); grey and dye(s, k.CREAM, grey * ss(.05, -.1, q[:, 1])); k.parts.append((s, None)); k.hd = s
        k.W0 = lambda: k.m.share(s, {'Head': ss(HD[2] - .045, HD[2] + .02, s.p[:, 2]), 'Neck': 1 - ss(HD[2] - .045, HD[2] + .02, s.p[:, 2])})
        no = ball(Z(0, yy(-.338), .088), (.036, .028, .029), nose, 9, 7); dye(no, '#ffd0d8', np.exp(-((no.p - Z(-.010, yy(-.355), .108)) ** 2).sum(1) / .00016)); k.parts.append((no, 'Head'))
        f = Field(HD - .26, HD + .14, .0082); f.limb(Z(0, -.02, .030), Z(0, yy(-.262), .030 + .02 * grin), .058, .026, .02); f.halve(2, HD[2] + .040, -1); j = blob(f, 230, k.CREAM); dye(j, '#c23f6a', ss(HD[2] + .030, HD[2] + .038, j.p[:, 2])); k.parts.append((j, 'jaw')); tg = ball(Z(0, yy(-.17), .040), (.022, .070, .010), '#ff7f9a', 8, 5); k.parts.append((tg, 'jaw'))
        if teeth: k.parts += [(horn([Z(x, yy(-.292), .062), Z(x * 1.05, yy(-.302), .034), Z(x * 1.05, yy(-.300), .010 + .010 * (x < 0))], .0135, 6, 'white', 3), 'Head') for x in (.012, -.013)]
        for x, l in ((1, lids_[0]), (-1, lids_[1])): k.parts.append((eye(Z(.070 * x * thin, -.104, .170), er, (.30 * x, -1, .02), iris, '#fff4d0', .50, 1, .30, k.DARK, l), 'Head'))
        if brow: k.parts += [(lock([Z(.028 * x, -.135, .218), Z(.080 * x, -.128, .246), Z(.150 * x, -.085, .252)], [.012, .026, .008], [.012, .015, .006], (0, -1, .5), k.CREAM if grey else k.DARK, None, 4, .3, 5), 'Head') for x in (1, -1)]
        for x in (1, -1):      # whiskers
            for i, (a, l) in enumerate(((16, .15), (-4, .17), (-24, .13))): d = V(math.cos(math.radians(a)) * x, -.18, math.sin(math.radians(a))); p = Z(.036 * x, yy(-.262), .082); w = pipe([p, p + d * l * .6, p + d * l + V(0, .02, -.025)], [.0042, .0036, .0022], 4, 3, 'white'); k.parts.append((w, 'Head'))
        return s
    def ears(k, L=.29, W=.170, inner='#ff9a8a', out=(1.0, 1.0), tip=None):
        for x, o in ((1, out[0]), (-1, out[1])):
            e = leaf(L, W, k.FUR, -.42, .30, 6, inner, .62, 0, .015); y = -e.p[:, 1] / L; up_ = e.normals()[:, 2] > 0; e.c[:] = C(k.FUR); dye(e, inner, (~up_) * ss(.05, .3, y) * .85); dye(e, tip or k.DARK, up_ * ss(.45, 1.0, y) * .8); e = hang(e, k.Z(.098 * x, .035, .208), (x * .52 * o, .06, -.80 / o), (x * .9, .25, .55)); k.parts.append((e, 'ear' + ('L' if x > 0 else 'R')))
    def tail(k, r=(.046, .034, .026, .021, .019), wick=True, h=.135):
        P = k.T; s = pipe([P[0] - V(0, .06, -.02), *P], [r[0] * 1.2, *r], 8, 16, '#f0a08a', bump=None); t = np.clip((s.p[:, 1] - P[0][1]) / (P[-1][1] - P[0][1]), 0, 1); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.array(P), axis=0), axis=1))]); dye(s, k.FUR, ss(.30, .05, t)); bars = np.sin(np.linalg.norm(s.p - P[0], axis=1) * 170); dye(s, '#d86f86', ss(.2, .9, bars) * ss(.15, .35, t) * .55)
        k.parts.append((s, lambda: k.m.smooth(s, k.m.weigh(s.p, ['Hips', 'tail1', 'tail2', 'tail3', 'tail4'], .02), 2))); c = candle(h, .034, 5, tris=170, puddle=1.1); k.parts.append((at(c, P[-1] - V(0, 0, .012)), 'tail4'))
    def body(k, tris=1500, **kw):
        m = k.m; b = m.flesh(tris, k.FUR, **{**dict(chest=.92, belly=1.12, hips=1.05, arms=.92, fore=1.12, legs=1.02, calf=1.0, muscle=.85, hunch=.55, vox=.0125), **kw}); n = b.normals(); dye(b, k.CREAM, ss(-.2, -.75, n[:, 1]) * ss(.13, .05, np.abs(b.p[:, 0])) * ss(k.J['Hips'][2] - .1, k.J['Hips'][2], b.p[:, 2])); spots(b, k.DARK, 3, 11, .3, .06, ss(-.1, .4, n[:, 1]) * .5); k.bd = b; k.parts.append((b, lambda: m.wear(b))); return b
    def fur(k, n=90, ln=.085, where_=None, seed=3, s=None, flow=None, col=None, tip=None):
        s = s or k.bd; J = k.J; fl = flow or (lambda P_, N_: np.stack([np.sign(P_[:, 0]) * .25 * (np.abs(P_[:, 0]) > J['LeftArm'][0]), np.full(len(P_), .35), np.full(len(P_), -.8)], 1)); u = fur_on(s, n, ln, .062, fl, col, tip or '#f0b060', where_, seed, .16, 1); k.parts.append((u, lambda: k.of(s)[:, u.root])); return u
    def of(k, s):
        """the weights that skin will wear"""
        for q, w in k.parts:
            if q is s: return k.W0() if w is None else w() if callable(w) else w
        raise ValueError
    def limbs(k, claws='#6a4a7a', size=1.18, long=1.42, feet=None):
        m = k.m
        for s in ('Left', 'Right'): h = m.hand(s, k.FUR, True, 3, 1.0, claws, 380); dye(h, '#ffb0a0', ss(.4, .9, -h.normals()[:, 2]) * .5); k.parts.append((h, s + 'Hand')); F_ = m.foot(s, feet or '#f0a08a', size, 3, claws, 330, long=long); k.parts.append((F_, (lambda F_, s: lambda: m.weigh(F_.p, [s + 'Foot', s + 'ToeBase'], .012))(F_, s)))
    def close(k, reach=.09, rays=14):
        P = []
        for s, w in k.parts + k.flames(): w = k.W0() if w is None and s is k.hd else w; P.append((s, w() if callable(w) else w))
        k.m.one(P, reach=reach, rays=rays)
    # ------------------------------------------------ what goes along with every movement
    CH = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'tail1', 'tail2', 'tail3', 'tail4']
    def life(k, a=1.0, n=1, tail=0.0, side=0.0, jaw=0.0, wind=0.0, more=None):
        """a: how lively; n: beats a round; tail: raised by so many degrees a joint (it is held up against the body's lean by itself); wind: how far the flames lie back; more(u, p, s) before the flames are set upright"""
        m = k.m
        def f(u, p, s):
            G, _ = where(m, p, ['Hips']); lean = math.degrees(math.atan2(-G['Hips'][1, 2], G['Hips'][2, 2])); p.rot('tail1', -.9 * float(np.clip(lean, -50, 50)) + 5 * a * S_(u * n * 2, .1) - tail, 0, 0)
            for i in range(4): p.rot('tail%d' % (i + 1), (0 if i == 0 else -tail * .8 + 3 * a * S_(u * n * 2, .05 - .1 * i)), side + (9 * a) * S_(u * n, -.09 * i))
            for x, sg in (('L', 1), ('R', -1)): p.rot('ear' + x, 5 * a * S_(u * n * 2, .05), 0, sg * (-4 * a + 9 * a * S_(u * n * 2, .15)))
            p.rot('jaw', jaw + 3 * a + 3 * a * S_(u * n, .3))
            if more: more(u, p, s)
            k.upright(p, s, wind)
        return f
    def upright(k, p, s, wind=0.0):
        """every flame stands up, whatever carries it, and flickers"""
        G, _ = where(k.m, p)
        for i, (n, (par, h, _a)) in enumerate(k.fl.items()): w = 7 * math.sin(s * 17 + i * 2.1) + 5 * math.sin(s * 29 + i * 4.7); p.R[n] = G[par].T @ R(-wind + w * .8, w, 0)
