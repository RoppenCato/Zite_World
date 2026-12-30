"""The dawnling, the magician's little dragon (Robin, 2026-12-30: "a magical little dragon pet ... a small dragon that follows her and attacks enemies"). A cat with wings, born out of the light of a crystal.
    LIMIT=600 python tools/zite/bl.py tools/zite/make/pets/dawnling.py [try]        into out/game/models/pets/dawnling.glb (try: work/pets/)
Modelled four times as large as it is (one unit = 25 cm) and shrunk before it is saved. What shines (alpha) is what the game colours to the school of its breath: horns, brow stone, ears' inside, wing glass, back stones, tail flower, freckles.
Face: eyes turn (eyeL/R), lids come from above (lidL/R) and below (undL/R): shut, sleepy, laughing, wide, cross."""
import os, sys
_H = os.path.dirname(os.path.abspath(__file__))
for _q in ('../mobs_d', '../mobs_c', '../mobs_b', '../..'): sys.path.insert(0, os.path.normpath(os.path.join(_H, _q)))
from dragon import *
K = .25
BACK, WARM, DEEP, BELLY = '#ff867a', '#ffb072', '#9a3f9c', '#ffedc4'      # rose of the dawn, its gold, the last of the night, morning
GLASS = ('#ffc873', '#ff9fc4', '#8fe4f4')
# ---------------------------------------------------------------- bones
Rg = Rig({'body': (None, (0, .06, .74)), 'hips': ('body', (0, .24, .64), (0, .40, .58), .20), 'spine': ('body', (0, .16, .68), (0, -.02, .74), .24), 'chest': ('spine', (0, -.04, .74), (0, -.18, .84), .22), 'neck': ('chest', (0, -.24, .92), (0, -.34, 1.08), .13), 'head': ('neck', (0, -.36, 1.10), (0, -.60, 1.36), .30),
    'jaw': ('head', (0, -.60, 1.17), (0, -.96, 1.12), .10)})
r = Rg; EC = V(.222, -.700, 1.415); ER = .200; ED = unit(V(.33, -1, .05)); EU = unit(V(0, 0, 1) - ED * ED[2]); EA = np.cross(ED, EU)      # the left eye: its middle, how large, where it looks, its up, its side axis
r.pair('eye', 'head', EC, EC + ED * .1, .1); r.pair('lid', 'head', EC, EC + EU * .1, .1); r.pair('und', 'head', EC, EC - EU * .1, .1); r.pair('ear', 'head', (.36, -.40, 1.44), (.74, -.20, 1.62), .06)
r.pair('fUp', 'chest', (.17, -.15, .66), (.20, -.10, .40), .08); r.pair('fLo', 'fUp', (.20, -.10, .40), (.20, -.15, .13), .06); r.pair('fFt', 'fLo', (.20, -.15, .13), (.20, -.27, .06), .07)
r.pair('hUp', 'hips', (.19, .30, .54), (.25, .18, .34), .13); r.pair('hLo', 'hUp', (.25, .18, .34), (.23, .38, .16), .07); r.pair('hFt', 'hLo', (.23, .38, .16), (.23, .22, .06), .07)
TL = [V(0, .50, .57), V(0, .76, .50), V(0, 1.02, .47), V(0, 1.28, .50), V(0, 1.52, .60), V(0, 1.74, .76)]; NT = 5
for i in range(NT): r.bone('tail%d' % (i + 1), 'tail%d' % i if i else 'hips', TL[i], TL[i + 1], .12 - .018 * i)
class Wings(Dragon):
    """dragon.py's skins and ribs on this little one's bones"""
    def __init__(b, r): b.__dict__.update(r.__dict__); b.r = r; b.h = 1.0; b.span = 1.0; b.len = 1.0; b.nf = 3; b.J = b.head; b.w = Wing(r, 'chest', dict(S=V(.15, .0, .95), E=V(.50, .14, 1.30), W=V(.98, -.04, 1.42), F1=V(1.86, .02, 1.46), M1=V(1.44, -.10, 1.50), F2=V(1.74, .66, 1.22), M2=V(1.42, .28, 1.40), F3=V(1.12, 1.02, 1.04), M3=V(1.10, .50, 1.28)), 3, .05); b.__dict__.update({k: getattr(r, k) for k in ('bones', 'head', 'tip', 'rad', 'order')}); b.wing_bones = [q + s for q in [x[0] for x in b.w.B] for s in 'LR']
w = Wings(r); W_ = w.w; HEADS = ('jaw', 'head', 'eyeL', 'eyeR', 'lidL', 'lidR', 'undL', 'undR', 'earL', 'earR')
W_.set('spread', **{q: (W_.rest[q][:, 0], W_.rest[q][:, 1]) for q in W_.rest})
W_.set('fold', wing=((.30, .66, .30), (.95, -.25, .30)), fore=((.10, -.84, .30), (.95, .10, .30)), fin1=((.06, .98, -.10), (1, -.05, .1)), fin2=((.02, .92, -.30), (1, 0, .05)), fin3=((-.02, .84, -.50), (1, 0, .0)))
W_.set('lie', wing=((.42, .70, -.40), (.80, -.20, .55)), fore=((.22, -.74, .46), (.94, .10, .30)), fin1=((.05, .84, -.52), (1, 0, .1)), fin2=((.02, .74, -.66), (1, 0, .05)), fin3=((-.02, .62, -.80), (1, 0, 0)))
W_.set('up', wing=((.50, .10, .86), (-.86, .0, .50)), fore=((.44, -.10, .90), (-.88, .0, .46)), fin1=((.52, .10, .86), (-.86, .10, .50)), fin2=((.44, .60, .62), (-.70, -.10, .70)), fin3=((.20, .92, .10), (-.30, .10, .95)))
W_.set('down', wing=((.90, .06, -.34), (.36, .0, .93)), fore=((.92, -.24, -.36), (.38, .0, .92)), fin1=((.80, .06, -.60), (.60, .05, .80)), fin2=((.60, .62, -.52), (.50, .20, .84)), fin3=((.20, .92, -.34), (.10, .35, .92)))
def limb_w(s, but=()): return r.smooth(s, r.weigh(s, but=HEADS + tuple(w.wing_bones) + tuple(but)), 3)
# ---------------------------------------------------------------- body
def trunk():
    f = Field(V(-.62, -.62, -.04), V(.62, 1.95, 1.35), .021); f.ell(V(0, -.12, .80), V(.275, .27, .28)); f.ell(V(0, .13, .66), V(.325, .31, .30), .08); f.ell(V(0, .34, .62), V(.27, .23, .24), .08); f.chain([V(0, -.16, .88), V(0, -.28, 1.00), V(0, -.40, 1.16)], [.235, .215, .20], .08)
    f.chain([V(0, .38, .60)] + TL, [.20, .150, .120, .098, .078, .060, .040], .06)
    for x in (1, -1):
        X = V(x, 1, 1); f.chain([V(.16, -.15, .68) * X, V(.20, -.10, .40) * X, V(.20, -.15, .14) * X], [.125, .092, .080], .05); f.ell(V(.20, -.205, .075) * X, V(.102, .135, .078), .03); [f.ell(V(.20 + d, -.315 + abs(d) * .25, .055) * X, V(.036, .050, .048), .018) for d in (-.058, 0, .058)]
        f.ell(V(.215, .26, .46) * X, V(.150, .215, .20), .05); f.chain([V(.25, .18, .34) * X, V(.235, .36, .17) * X], [.105, .078], .05); f.ell(V(.235, .27, .070) * X, V(.105, .165, .074), .03); [f.ell(V(.235 + d, .125 + abs(d) * .25, .052) * X, V(.038, .050, .046), .018) for d in (-.060, 0, .060)]
    s = blob(f, 2040, BACK, 1); p = s.p; n = s.normals(); x, y, z = p.T; dye(s, WARM, ss(.75, 1.05, z) * ss(.1, -.2, y) * .55); t = ss(.55, 1.60, y); dye(s, '#d95a9a', ss(.45, .95, y) * .8); dye(s, DEEP, t)
    leg = ss(.30, .10, z) * (y < .5); dye(s, '#c04a94', leg * .95); dye(s, DEEP, ss(.13, .05, z) * (y < .5) * .75)
    core = (np.abs(x) < .30); low = ss(-.10, -.62, n[:, 2] + .75 * np.minimum(0, n[:, 1] + .1) * (y < .1)) * ss(.36, .46, z + .0 * y) * core * (1 - ss(.55, 1.2, y)) + ss(.25, -.35, n[:, 2]) * ss(.5, .7, y) * (1 - ss(1.1, 1.5, y)); low = np.clip(low * ss(.27, .17, np.abs(x)), 0, 1); dye(s, BELLY, low); q = z * .9 - y * .5; dye(s, '#ffc59a', low * ss(.72, .98, np.sin(q * TAU * 7.5)) * .8); s.a = 1 - .18 * low * (y < .2)
    return s, limb_w(s)
# ---------------------------------------------------------------- head
def copyf(f): g = Field.__new__(Field); g.__dict__.update(f.__dict__); g.d = f.d.copy(); return g
MW, MB = .235, -.70      # the mouth: half its width, how far back it goes
def mouth_z(x, y): return 1.138 + .075 * ss(.03, .25, np.abs(x)) ** 1.4 + .020 * ss(-.95, -.72, y) - .010 * np.exp(-(x / .045) ** 2)      # the line between the lips: it smiles
def inside(X, Y): return np.maximum(np.abs(X) - MW, Y - MB)
def skull():
    def flesh(f): f.ell(V(0, -.50, 1.37), V(.440, .400, .365)); f.ell(V(0, -.845, 1.215), V(.235, .185, .150), .10); [f.ell(V(x * .245, -.66, 1.195), V(.175, .185, .150), .07) for x in (1, -1)]; f.ell(V(0, -.985, 1.262), V(.085, .055, .050), .05); return f
    lo, hi = V(-.62, -1.12, .90), V(.62, .02, 1.86); f = flesh(Field(lo, hi, .0175)); [f.ell(EC * V(x, 1, 1) + ED * V(x, 1, 1) * .055, V(.176, .176, .186), .02, None, True) for x in (1, -1)]
    whole = blob(copyf(f), 1500, BACK); f.put(lambda X, Y, Z: np.maximum(np.maximum(np.abs(Z - mouth_z(X, Y) + .010) - .012, inside(X, Y) + 0 * Z), -(Z - .9)), V(-.4, -1.12, .9), V(.4, -.60, 1.3), .0, True); f.ell(V(0, -.84, 1.168), V(.165, .130, .040), .012, None, True); s = blob(f, 1980, BACK); p = s.p; n = s.normals(); x, y, z = p.T
    dye(s, WARM, ss(1.35, 1.72, z) * ss(-.15, -.62, y) * .85); dye(s, '#ff5f7c', ss(-.42, -.12, y) * .55); muz = ss(1.335, 1.22, z + .22 * np.abs(x) * 0) * ss(-.40, -.66, y); dye(s, BELLY, muz * .96); dye(s, '#ff9f98', np.exp(-(((np.abs(x) - .315) / .085) ** 2 + ((z - 1.225) / .055) ** 2)) * (y < -.6) * .85)
    ml = mouth_z(x, y); ins = (inside(x, y) < .01) & (np.abs(z - ml + .012) < .055) & (np.abs(n[:, 2]) > .55) & (y > -1.0) & ((n[:, 2] < 0) == (z > ml - .012)); dye(s, '#a22c5c', ins * 1.0)
    k = ss(.0, .12, MW - np.abs(x)) * ss(.0, .14, MB + .02 - y) * (z < ml - .010); W = np.zeros((len(r.order), len(p))); W[r.ix('jaw')] = k; W[r.ix('head')] = 1 - k; J0 = V(0, -.60, 1.17); s.p = s.p + k[:, None] * ((s.p - J0) @ R(-4.2, 0, 0).T + J0 - s.p); s.n = None; s.normals(); L = [(s, W)]; C_ = []
    for f_ in np.linspace(-1, 1, 15):
        z_ = 1.15; a_ = f_ * 1.10
        for _ in range(4): h = on_skin(whole, V(0, -.80, z_) + V(math.sin(a_) * .9, -math.cos(a_) * .9, 0), V(-math.sin(a_), math.cos(a_), 0)); z_ = float(mouth_z(h[0], h[1]))
        C_.append(h)
    C_ = np.array(C_); C_[0] += V(0, 0, .012); C_[-1] += V(0, 0, .012); L.append((pipe(C_, [.005, .012] + [.0085] * 11 + [.012, .005], 4, 15, '#8a2f62'), 'head'))
    tg = ball((0, 0, 0), (.085, .120, .024), '#ff7f9c', 8, 5); L.append((horn([(.118, -.992, 1.165), (.122, -1.004, 1.118)], .019, 5, '#fffdf4', 3), 'head')); L.append((at(tg, (0, -.83, 1.118), (4, 0, 0)), 'jaw'))
    for x in (1, -1): L += [(ball((x * .052, -1.030, 1.272), (.017, .012, .013), '#7a2a5a', 7, 5), 'head')]
    return L
def sheet1(N, col, c):
    m, k = N.shape[:2]; i, j = np.meshgrid(np.arange(m - 1), np.arange(k - 1), indexing='ij'); a = (i * k + j).ravel(); s = Skin(N.reshape(-1, 3), np.concatenate([np.stack([a, a + k, a + k + 1], 1), np.stack([a, a + k + 1, a + 1], 1)])); s = paint_(s, col); s.n = None; s.normals()
    if (s.n * (s.p - c)).sum() < 0: s.f = s.f[:, ::-1]; s.n = None; s.normals()
    return s
def eye(k):
    """k 1 its left, -1 its right: the ball, the lights in it (always up to its right, as the sun stands), the lids"""
    X = V(k, 1, 1); c, d, u = EC * X, ED * X, EU * X; a = np.cross(d, u); B = np.stack([a, -np.cross(a, d) * -1 if 0 else np.cross(d, a), d], 1); n = 18; ring = [(0, 0), (27, 0), (28.5, 1), (40, 1), (51, 1), (52.5, 2), (56, 2), (57.5, 3), (72, 3), (96, 3)]; P = []; tag = []
    for q, t in ring: A = np.arange(n) / n * TAU; s_, c_ = math.sin(math.radians(max(q, .01))), math.cos(math.radians(max(q, .01))); P.append(np.stack([np.cos(A) * s_ * ER * .96, np.sin(A) * s_ * ER * 1.03, np.full(n, c_ * ER)], 1)); tag += [t] * n
    s = loft(np.array(P)[::-1], 'white', (False, False)); tag = np.array(tag).reshape(len(ring), n)[::-1].ravel()[:len(s.p)]; up = s.p[:, 1] / ER; col = np.empty((len(s.p), 3)); gr = lambda c0, c1, lo, hi: mix(np.broadcast_to(C(c0), col.shape), np.broadcast_to(C(c1), col.shape), ss(lo, hi, up)); cs = [gr('#3a1c74', '#1c0f3a', -.4, .1), gr('#6ff2ff', '#7a3fe0', -.62, .34), gr('#3a2a9a', '#1c0f3a', -.6, .0), gr('#ffffff', '#cfc0f4', .1, .8)]
    for t in range(4): s.c[tag == t] = cs[t][tag == t]
    s.a[tag == 1] = .55; s.p = s.p @ B.T + c; s.n = None; s.normals()
    if (s.n * (s.p - c)).sum() < 0: s.f = s.f[:, ::-1]; s.n = None; s.normals()
    Q = 'L' if k > 0 else 'R'; L = [(s, 'eye' + Q)]
    for (px, py, rr) in ((-.40, .44, .078), (.34, -.40, .036)): v = unit(d * 1.0 + V(1, 0, 0) * px * .9 + u * py * .9); q = at(turn([(rr, 0), (rr * .6, .002), (.0001, .003)], 11, '#ffffff'), c + v * ER, aim(v)); q.p = c + unit(q.p - c) * ER * 1.010; q.n = None; q.normals(); L.append((glow(q, None, .1), 'eye' + Q))
    def lid(e0, e1, col, R_, edge):
        ph = np.linspace(.05, math.pi - .05, 10); E = np.radians(np.linspace(e0, e1, 6 if e1 > 200 else 4)); N = np.array([[c + R_ * (math.cos(f) * a + math.sin(f) * (math.cos(e) * d + math.sin(e) * u)) for f in ph] for e in E]); q = sheet1(N, col, c)
        m = pipe([c + R_ * 1.012 * (math.cos(f) * a + math.sin(f) * (math.cos(E[0]) * d + math.sin(E[0]) * u)) for f in ph], [.004, .015, .018, .015, .004], 4, 10, edge); return [q, m]
    L += [(q, 'lid' + Q) for q in lid(82, 240, '#ff8f78', ER * 1.095, '#5a1f5e')] + [(q, 'und' + Q) for q in lid(-66, -170, '#ffb59a', ER * 1.075, '#c8527c')]; return L
def crystal_horn(P, rr, n=5):
    s = pipe(P, rr, n, 7, '#ffffff', ends=('flat', 'tip'), bump=lambda t, a: .09 * math.sin(t * 24)); s = crisp(s, 24); d = np.asarray(P[-1], float) - P[0]; t = np.clip((s.p - P[0]) @ d / (d @ d), 0, 1); L_ = np.array([lab(C(q)) for q in ('#9a4fe0', '#ff7fc8', '#ffc878', '#b8f6ff')]); s.c = unlab(np.stack([np.interp(t, [0, .3, .65, 1], L_[:, i]) for i in range(3)], 1)); s.a = 1 - ss(.0, .5, t) * .42; return s
def dress():
    L = []
    for k in (1, -1):
        X = V(k, 1, 1); Q = 'L' if k > 0 else 'R'; L.append((crystal_horn([V(.175, -.36, 1.66) * X, V(.225, -.24, 1.83) * X, V(.265, -.02, 1.95) * X, V(.275, .22, 1.97) * X], [.070, .060, .042, .004]), 'head')); L.append((crystal_horn([V(.30, -.20, 1.56) * X, V(.37, -.06, 1.64) * X, V(.42, .10, 1.66) * X], [.044, .034, .004]), 'head'))
        A_ = [V(.355, -.36, 1.50), V(.375, -.38, 1.42), V(.365, -.36, 1.33)]; E_ = [V(.52, -.16, 1.86), V(.80, -.12, 1.62), V(.62, -.10, 1.30)]; N = []      # the ear: a fin on three rays
        for v in np.linspace(0, 1, 9): i = min(1, int(v * 2)); q = v * 2 - i; a_, e_ = lerp(A_[i], A_[i + 1], q), lerp(E_[i], E_[i + 1], q); sc = 1 - .30 * math.sin(math.pi * q); mid_ = V(.02, -.06, .03) * math.sin(math.pi * q); N.append([a_ + (e_ - a_) * sc * t + mid_ * t for t in (0, .35, .7, 1)])
        e = cloth(np.array(N) * X, '#ff7d72', .016, '#ff7d72'); e.normals(); d = np.min([np.linalg.norm(e.p * X - q, axis=1) for q in A_], 0); t = np.clip(d / .40, 0, 1); ramp_ = [lab(C(q)) for q in ('#ff7d72', '#ff9f8c', '#d95a9a', DEEP)]; e.c = unlab(np.stack([np.interp(t, [0, .35, .7, 1], [q[i] for q in ramp_]) for i in range(3)], 1)); m = (e.n[:, 1] < 0) * ss(.05, .25, t) * ss(1, .75, t); dye(e, '#ffc88a', m * .9); e.a = 1 - .30 * m; L.append((e, 'ear' + Q))
        for a_, e_ in zip(A_, E_): L.append((pipe([a_ * X, lerp(a_, e_, .5) * X + V(0, -.012, .012), (a_ + (e_ - a_) * 1.10) * X], [.022, .016, .003], 4, 4, '#b8448f', ends=('flat', 'tip')), 'ear' + Q))
        for a_, b_, q in ((.330, 1.300, .022), (.375, 1.250, .017), (.330, 1.205, .014)): hit = V(a_ * k, -.80, b_); L.append((glow(at(turn([(q, 0), (.0001, q * .4)], 6, '#fff3c0'), V(0, 0, 0), aim(V(k * .62, -.78, 0))), None, .15), ('head', hit)))
    g = crisp(gem(.13, .055, 6, '#fff0c8', .5, a=.25), 20); L.append((g, ('head', None))); return L
# ---------------------------------------------------------------- back, tail, wings
def on_skin(s, o, d):
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons(s.p.tolist(), s.f.tolist()); h = t.ray_cast(Vector(o), Vector(unit(d))); return None if h[0] is None else np.array(h[0])
def shard(h, rr, n, cols, a=.45, seed=0):
    s = turn([(rr * .50, 0), (rr, h * .30), (rr * .72, h * .64), (.0002, h)], n, '#ffffff'); q = s.p[:, 2] / h; s.p[:, 0] += .10 * h * q ** 2 * math.sin(seed * 2.4); L_ = np.array([lab(C(c)) for c in cols]); s.c = unlab(np.stack([np.interp(q, np.linspace(0, 1, len(cols)), L_[:, i]) for i in range(3)], 1)); s.a = np.full(len(s.p), a); return crisp(s, 20)
ST = ('#ff6fa8', '#ffb057', '#ffd98a')
def stones(tr, sk):
    L = []; g = rng(4)
    for i, (y, b) in enumerate(((-.30, 'neck'), (-.13, 'chest'), (.05, 'spine'), (.23, 'hips'), (.41, 'hips'), (.62, 'tail1'), (.84, 'tail2'), (1.08, 'tail3'), (1.32, 'tail4'))):
        h = on_skin(tr, (0, y, 2.2), (0, 0, -1)); q = 1 - abs(i - 2.2) / 8.5; c = shard(.165 * q, .066 * q, 4, ST, .5, i); L.append((at(c, h - V(0, 0, .012), (-14, 0, 0), (.62, 1.25, 1)), b))
    e, d = TL[-1], unit(TL[-1] - TL[-2]); M = aim(d, (0, 0, 1))      # the tail's flower
    def petal(h, rr, sd, ca): c = shard(h, rr, 5, ('#8f49dc', '#ff74bd', '#ffc06a', '#ffe9ae'), .5, sd); c.a = .85 - .45 * ss(0, h * .6, c.p[:, 2]); return c
    L.append((at(petal(.36, .085, 1, 0), e - d * .05, M), 'tail5')); L += [(at(petal(.24, .062, 2 + i, 0), e - d * .04, M @ R(0, 0, a) @ R(44, 0, 0)), 'tail5') for i, a in enumerate((0, 72, 144, 216, 288))]
    h = on_skin(sk, (0, -1.4, 1.60), (0, 1, 0)); L.append((at(shard(.115, .058, 6, ('#ff74bd', '#ffc06a', '#ffe9ae'), .4), h + V(0, .035, -.01), (58, 0, 0), (1, 1.25, 1)), 'head')); return L
def glass_wings():
    def tone_(s):
        k = s.f.ravel(); u, v = s.u[k], s.v[k]; s.keep = k; pan = s.pan; s.facet(); c = s.p.reshape(-1, 3, 3).mean(1); uu = np.repeat(u.reshape(-1, 3).mean(1), 3); g = rng(7 + pan); f = len(s.f); m = np.repeat(np.clip(g.normal(.5, .28, f), 0, 1), 3); a, b, d = (lab(C(q)) for q in GLASS); base = lab(C('#ff8f9c')); col = lerp(lerp(a, b, m[:, None]), d, ss(.45, 1.0, uu)[:, None]); col = lerp(base, col, ss(.0, .42, uu)[:, None]); col[:, 0] += np.repeat(g.uniform(-.045, .035, f), 3); s.c = unlab(col); s.a = 1 - (.10 + .22 * ss(.1, .8, uu))
    out = []
    for i, (s, W) in enumerate(w.membranes(nu=5, nv=2, scallop=.20, sag=.05, paint=None)):
        s.pan = s.pan if hasattr(s, 'pan') else i; s = twin_info(s, i, out); tone_(s); out.append((s, W[:, s.keep]))
    return out
def twin_info(s, i, out):
    if not hasattr(s, 'u'): m, k = SH[i // 2]; U, V_ = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, k), indexing='ij'); s.u, s.v = U.ravel(), V_.ravel(); s.pan = i // 2
    return s
SH = [(5, 3), (5, 3), (5, 6), (5, 3)]
# ---------------------------------------------------------------- how it holds itself
AX = {Q: np.cross(ED * V(k, 1, 1), EU * V(k, 1, 1)) for Q, k in (('L', 1), ('R', -1))}
def lids(p, up=0.0, lo=0.0, only='LR'):
    """0 open, 1.3 (with lo .45) shut, below 0 wide; up .55 with lo 1.7 laughs"""
    for Q in only: p.turn('lid' + Q, AX[Q], -100 * up); p.turn('und' + Q, AX[Q], 48 * lo)
def eyes(p, yaw=0, pitch=0): [p.rot('eye' + Q, pitch, yaw) for Q in 'LR']
def ears(p, up=0, back=0, tw=0): [(p.lift('ear' + Q, up + (tw if Q == 'L' else 0)), p.swing('ear' + Q, -back)) for Q in 'LR']
def blink(u, *at_): return 1.25 * max([bump(u, a - .022, a, a + .03) for a in at_] + [0])
def tail(p, u, sway=8, up=0, lag=.10, curl=0, turns=1, side=0): [p.rot('tail%d' % (i + 1), -up - curl * i * .5, side + sway * (.6 + .25 * i) * S(u * turns, -lag * i)) for i in range(NT)]
def beat(p, c, amp=1.0, rest=0.0):
    """one stroke of the wings a turn of c; rest: how far they lie folded"""
    q = .5 + .5 * math.sin(TAU * c); t = math.sin(TAU * (c - .16)); W_.pose(p, {'up': q * amp + .02, 'down': (1 - q) * amp + .02, 'spread': .35 + (1 - amp) * .8, 'fold': rest * 2.2 + 1e-6}, flap=6 * t * amp, tip=-1.2 * t * amp)
def hang(p, u, pitch=-40, k=1.0):
    """upright in the air as a child on a swing: paws before the breast, hind legs hanging"""
    p.rot('body', pitch); p.rot('chest', 5); p.rot('neck', 16); p.rot('head', -pitch - 27)
    for i, Q in enumerate('LR'): d = 5 * S(u, .13 * i); p.rot('fUp' + Q, 6 + d * .5, 0, 0); p.rot('fLo' + Q, -58 + d); p.rot('fFt' + Q, 40); p.rot('hUp' + Q, 34 + d); p.rot('hLo' + Q, -26 - d); p.rot('hFt' + Q, 34 - d)
HOV = .16
def idle(u, p):
    c = u * 9; hang(p, u * 2); p.move('body', .035 * S(u), .02 * S(u * 2, .1), HOV - .045 * S(c, -.08) + .035 * S(u * 2)); beat(p, c); tail(p, u, 9, 6, .10, 7, 2); p.rot('head', 2 * S(u * 2, .2), 7 * S(u, .12), 4 * S(u, .35)); eyes(p, 9 * key(u, (0, 0), (.30, 0), (.36, 1), (.56, 1), (.62, -1), (.80, -1), (.86, 0), (1, 0)), 2 * S(u)); lids(p, blink(u, .335, .60, .66), blink(u, .335, .60, .66)); ears(p, 5 * S(u * 2, .1), 4 * S(u * 2, .3), 10 * bump(u, .40, .44, .50)); p.rot('jaw', 2 + 2 * S(u * 2))
def fly(u, p):
    c = u * 2; p.rot('body', -4 + 2.5 * S(c, .2)); p.move('body', 0, 0, HOV + .06 - .055 * S(c, -.08)); p.rot('chest', -2 * S(c, .2)); p.rot('neck', 10); p.rot('head', -14 - 2 * S(c, .15), 2 * S(u)); beat(p, c, 1.0); tail(p, u, 7, -4 + 3 * S(c, .1), .12, -1)
    for i, Q in enumerate('LR'): p.rot('fUp' + Q, 62 + 3 * S(u, .3 * i)); p.rot('fLo' + Q, -20); p.rot('fFt' + Q, 46); p.rot('hUp' + Q, 58 + 4 * S(u, .3 * i)); p.rot('hLo' + Q, 14); p.rot('hFt' + Q, 40)
    ears(p, -8 + 4 * S(c), 26 + 5 * S(c, .2)); lids(p, .10, .12); p.rot('jaw', 5 + 2 * S(u))
HIT = .46
def breath(u, p):
    g = key(u, (0, 0), (HIT * .72, 1), (HIT, 0), (1, 0)); s_ = key(u, (0, 0), (HIT * .78, 0), (HIT, 1), (.74, .9), (.90, 0), (1, 0)); c = u * 4; q = 1 - .9 * max(g, 0); hang(p, u, -40 - 16 * g + 26 * s_); p.move('body', 0, .12 * g - .16 * s_ + .10 * bump(u, HIT, .62, .95), HOV + .05 * g - .04 * S(c, -.08)); beat(p, c, 1.0); p.rot('neck', -18 * g + 16 * s_); p.rot('head', 2 - 14 * g - 12 * s_ + 1.5 * S(u * 30) * s_, 0); p.rot('jaw', 6 * g + 44 * s_); tail(p, u, 5, 6 - 8 * s_, .1, 7 + 5 * g); ears(p, 14 * g - 4 * s_, 34 * s_); lids(p, -.12 * g + .42 * s_, .55 * s_ + .2 * g)
    for Q in 'LR': p.rot('fUp' + Q, 34 * s_ - 14 * g); p.rot('fLo' + Q, 20 * s_); p.rot('hUp' + Q, 16 * s_ - 14 * g)
def happy(u, p):
    e = bump(u, 0, .16, 1.0) if u < .16 else bump(u, .0, .80, 1.0) if u > .8 else 1.0; e = key(u, (0, 0), (.14, 1), (.84, 1), (1, 0)); c = u * 5; hang(p, u * 2, -40 - 6 * e); p.move('body', .05 * S(u * 4) * e, 0, HOV + .10 * e * abs(S(u * 2)) - .04 * S(c, -.08)); beat(p, c, 1.0); p.rot('body', 0, 0, 9 * S(u * 4) * e); p.rot('head', -5 * e, 4 * S(u * 4, .1) * e, -14 * S(u * 2, .05) * e); p.rot('jaw', 24 * e); lids(p, .60 * e, 1.75 * e); tail(p, u, 8 + 16 * e, 6, .06, 7, 4); ears(p, 16 * e + 6 * S(u * 4) * e, -6 * e)
    for i, Q in enumerate('LR'): p.rot('fUp' + Q, (-34 + 14 * S(u * 4, .5 * i)) * e); p.rot('hUp' + Q, 14 * S(u * 4, .5 * i) * e)
def seated(p, br=0.0, k=1.0):
    p.rot('body', -52 * k); p.move('body', 0, .02, -.285 * k + .006 * br); p.rot('spine', 4 * k); p.rot('chest', 7 * k - 1.2 * br); p.rot('neck', 12 * k); p.rot('head', 26 * k)
    for Q, x in (('L', 1), ('R', -1)): p.foot(('fUp' + Q, 'fLo' + Q, 'fFt' + Q), (.135 * x, -.250, .125), 0, 0, knee=(0, 1, 0)); p.foot(('hUp' + Q, 'hLo' + Q, 'hFt' + Q), (.285 * x, .02, .155), 0, -14 * x, knee=(x * .5, -1, .9))
def sit(u, p):
    br = S(u * 2); seated(p, br); W_.pose(p, {'fold': 1 - .22 * bump(u, .64, .69, .78), 'spread': .22 * bump(u, .64, .69, .78) + 1e-6}, flap=1.2 * br + 12 * bump(u, .64, .69, .78)); t = key(u, (0, 0), (.24, 0), (.31, 1), (.50, 1), (.58, -.7), (.78, -.7), (.86, 0), (1, 0)); p.rot('head', 2 * br * .5, 26 * t, 13 * bump(u, .30, .40, .52) - 6 * bump(u, .57, .66, .80)); eyes(p, 9 * key(u, (0, 0), (.22, 0), (.27, 1), (.33, .2), (.54, .2), (.57, -1), (.62, -.2), (.80, -.2), (.84, .3), (1, 0)))
    b = blink(u, .10, .28, .58, .84, .89); lids(p, b, b); ears(p, 3 * br + 14 * bump(u, .30, .36, .50), 0, 18 * bump(u, .17, .19, .22) + 18 * bump(u, .23, .25, .28)); [p.rot('tail%d' % (i + 1), (40, 18, 3, -2, -8)[i], (30, 36, 34, 30, 20)[i] + (5 * S(u, -.1 * i) * i * .5)) for i in range(NT)]
def sleep(u, p):
    br = S(u); p.move('body', 0, .06, -.345 + .010 * br); p.rot('body', 1); p.rot('spine', 10 - 1.4 * br, 6); p.rot('chest', 30 - 1.0 * br, 8); p.rot('neck', 48, 10); p.rot('head', -84 + 1.6 * br, 12, 10); lids(p, 1.30, .45); W_.pose(p, 'lie', flap=2.0 * br); ears(p, -26, 14, 14 * bump(u, .60, .62, .65)); p.rot('jaw', 1)
    [p.rot('tail%d' % (i + 1), (8, 6, 2, -4, -10)[i], (26, 40, 42, 38, 30)[i] + 2.5 * S(u, -.1 * i)) for i in range(NT)]
    for Q, x in (('L', 1), ('R', -1)): p.foot(('fUp' + Q, 'fLo' + Q, 'fFt' + Q), (.13 * x + .06, -.60, .125), 0, -8 * x, knee=(x, .6, .2)); p.foot(('hUp' + Q, 'hLo' + Q, 'hFt' + Q), (.36 * x, .14, .135), 0, -14 * x, knee=(x * .8, -1, .4))
def somersault(u, p):
    a = key(u, (0, 0), (.16, .04), (.78, .985), (1, 1)); t = bump(u, .10, .42, .82); e = bump(u, .55, .84, 1.0); c = u * 3; hang(p, u, -40); p.rot('body', -360 * a); z = key(u, (0, 0), (.14, -.12), (.46, .42), (.84, -.06), (1, 0)); p.move('body', 0, 0, HOV + z - .045 * S(c, -.08) * (1 - t)); beat(p, c, 1 - .7 * t, .9 * t); p.rot('head', 24 * t); p.rot('neck', 14 * t); p.rot('chest', 14 * t); tail(p, u, 5, 6 + 26 * t, .1, 7 * (1 - t)); lids(p, max(.95 * t, .60 * e), max(.95 * t, 1.75 * e)); p.rot('jaw', 22 * e); ears(p, 14 * e - 10 * t, 24 * t)
    for Q in 'LR': p.rot('fUp' + Q, -34 * t - 20 * e); p.rot('hUp' + Q, -52 * t); p.rot('hLo' + Q, 30 * t)
def hatch(u, p):
    """a ball that falls out of the light, finds that it has wings, and that they carry"""
    ball_ = key(u, (0, 1), (.16, 1), (.26, 0), (1, 0)); fr = key(u, (0, 0), (.17, 0), (.26, 1), (.46, 1), (.62, 0), (1, 0)); wo = bump(u, .56, .66, .84); hp = bump(u, .80, .90, 1.0); c = u * 16 if u > .2 else 3.2; turn_ = key(u, (0, 0), (.24, 1), (1, 1)); q = 1 - ball_
    p.rot('body', -40 * q); p.rot('body', 360 * turn_ if u < .24 else 0); z = key(u, (0, 2.6), (.24, .45), (.32, .18), (.46, .75), (.58, .25), (.74, .12), (1, 0)); p.move('body', .10 * S(u * 6) * fr, 0, HOV + z - .045 * S(c, -.08) * q)
    p.rot('chest', 5 * q + 26 * ball_); p.rot('spine', 20 * ball_); p.rot('neck', 16 * q + 40 * ball_); p.rot('head', 13 * q + 34 * ball_, 34 * key(u, (0, 0), (.54, 0), (.60, 1), (.68, 1), (.74, -1), (.80, -1), (.86, 0), (1, 0)), 6 * S(u * 8) * fr); beat(p, c, q, 1.0 * ball_); p.rot('jaw', 26 * fr + 20 * hp + 3)
    up = key(u, (0, 1), (.20, 1), (.25, -.22), (.46, -.22), (.56, 0), (1, 0)); b = blink(u, .53, .71, .78); lids(p, max(up, b, .60 * hp) if up >= 0 else up, max(max(up, 0), b, 1.75 * hp)); eyes(p, 10 * key(u, (0, 0), (.54, 0), (.58, 1), (.68, 1), (.72, -1), (.80, -1), (.84, 0), (1, 0)), -4 * fr); ears(p, 20 * fr + 10 * hp, 8 * fr - 6 * hp); [p.rot('tail%d' % (i + 1), 34 * ball_ - (6 + 3.5 * i) * q, 14 * S(u * 7, -.12 * i) * fr + 7 * S(u * 3, -.1 * i) * (1 - fr) * q) for i in range(NT)]
    for i, Q in enumerate('LR'): d = S(u * 9, .5 * i) * fr; p.rot('fUp' + Q, 6 * q - 60 * ball_ + 34 * d); p.rot('fLo' + Q, -58 * q - 40 * ball_ + 20 * d); p.rot('fFt' + Q, 40 * q); p.rot('hUp' + Q, 34 * q - 70 * ball_ - 34 * d); p.rot('hLo' + Q, -26 * q + 40 * ball_); p.rot('hFt' + Q, 34 * q)
CLIPS = dict(hatch=(4.0, hatch, 0), idle=(2.8, idle, 1), fly=(.8, fly, 1), breath=(1.2, breath, 0), happy=(1.8, happy, 0), sit=(5.0, sit, 1), sleep=(4.0, sleep, 1), somersault=(1.1, somersault, 0))
def small(r, k):
    for b in r.order: r.head[b] = r.head[b] * k; r.tip[b] = r.tip[b] * k
    r.parts = [(n, (setattr(s, 'p', s.p * k), s)[1], W) for n, s, W in r.parts]; r.clips = {n: (Q, T * k) for n, (Q, T) in r.clips.items()}; r.marks = {n: (b, tuple(np.asarray(q) * k)) for n, (b, q) in r.marks.items()}
def build():
    tr, TW = trunk(); P = [(tr, TW)]; sk = skull(); P += sk
    for k in (1, -1): P += eye(k)
    for s, b in dress():
        if isinstance(b, tuple):
            if b[1] is None: continue
            h = on_skin(sk[0][0], b[1] + V(b[1][0] * 1.2, -.5, 0), V(-b[1][0] * 1.2, .5, 0)); s, b = at(s, h if h is not None else b[1]), b[0]
        P.append((s, b))
    P += stones(tr, sk[0][0]); P += glass_wings(); P += w.ribs('#c04a94', r=.030, tip=DEEP, n=4, claw='#fff0cc')
    print(' '.join('%s:%d' % (b if isinstance(b, str) else 'x', len(q.f)) for q, b in P))
    keep = [(q.c.copy(), b) for q, b in P]; o_ = r.one(P, reach=.16, ao=.50, ground=None, sun=.34, low=.40, edge=.45, brush=.35); i = 0
    for c, b in keep:
        if isinstance(b, str) and b[:3] in ('lid', 'und'): o_.c[i:i + len(c)] = c
        i += len(c)
    r.marks['mouth'] = ('head', (0, -1.04, 1.14))
    return o_
def portrait(u, p):
    """for its picture: the wings high, the head turned to us, laughing"""
    p.rot('body', -30); p.rot('chest', 5); p.rot('neck', 10); p.rot('head', 14, 0, -9); W_.pose(p, {'up': .75, 'spread': .4}, flap=4); p.rot('jaw', 21); ears(p, 10, -6); lids(p, -.05, .30); eyes(p, -2, 0)
def main(a):
    build()
    for n, (t, f, l) in CLIPS.items(): r.clip(n, t, f, bool(l))
    small(r, K); A_ = os.path.normpath(os.path.join(_H, '..', '..', '..', '..')); o = os.path.join(A_, 'work', 'pets') if 'try' in a else os.path.join(A_, 'out', 'game', 'models', 'pets'); os.makedirs(o, exist_ok=True); r.save(os.path.join(o, 'dawnling.glb').replace('\\', '/'))
if __name__ == '__main__': main(args())
