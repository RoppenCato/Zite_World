"""the plain shirt he and she begin in, when nothing is on the chest: cornflower blue, of the same cloth as the patch on the warrior's first breeches, hanging out over the hips (so it hides the upper edge of whatever is on the legs: 33 mm off the skin at most, and the magician's skirt has an open rim at .98), its sleeves rolled above the elbow, laced at the neck.
A patch of the breeches on it in return. Not cream, so that the first jerkin (cream and rust) and the first robe (cream) are seen the moment they are put on. Under 1500 triangles."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *
BLUE, PALE, DEEP_, CREAM, OCHRE = '#62aef2', '#b4dcff', '#3c74d6', '#fff0cc', '#c98a4a'
def shirt(m):
    sex = m.sex; J = m.J; M = sex == 'm'; A, B_ = J['LeftArm'], J['LeftForeArm']; xe = float(lerp(A, B_, .80)[0]); tip = 1.372 if M else 1.408;  wide = .30 if M else .27; ax = lerp(A, B_, .8)
    keep = lambda X, Y, Z: np.minimum(np.minimum(Z - .936 - .026 * ss(.09, .16, np.abs(X)) - .004 * np.sin(np.arctan2(X, Y) * 5), xe - np.abs(X)), np.where((Y < .02) & (Z > tip - .03), np.maximum(np.abs(X) - np.maximum(Z - tip, 0) * wide, (tip - Z) * .9), 1))      # below the sleeve's end, above the hem, outside the slit at the throat
    keep2 = lambda X, Y, Z: np.minimum(keep(X, Y, Z), 1.500 + (.052 if M else .008) * X ** 2 / (X ** 2 + (Y - .015) ** 2 + 1e-5) + .22 * np.clip(Y, -.06, .09) - Z + .9 * np.maximum(np.hypot(X, Y - .015) - .075, 0))
    def out(X, Y, Z):
        a = np.arctan2(X, -(Y - .01)); body = ss(.27, .21, np.abs(X)); sl = ss(.24, .36, np.abs(X)) * ss(xe - .012, xe - .050, np.abs(X)); lat = ss(1.18, 1.26, Z) * ss(1.44, 1.38, Z) * ss(.10, .15, np.abs(X)) * body
        fold = np.sin(a * 6 + .8 * np.sin(a * 2 + 1)) * (.0060 * ss(1.24, 1.06, Z))
        return .012 + body * (.027 * ss(1.110, 1.030, Z) + .006 * ss(1.02, .94, Z) + fold + .006 * lat) + .006 * ss(1.40, 1.45, Z) * ss(.10, .14, np.abs(X)) * ss(.36, .28, np.abs(X)) + sl * (.011 + .0035 * np.sin(X * 70 + Y * 25))
    def more(f):
        if M: f.ell((0, -.004, 1.21), (.158, .116, .135), .05); f.ell((0, -.040, 1.33), (.150, .086, .070), .04)
        else: f.ell((0, .004, 1.15), (.128, .100, .105), .05); f.ell((0, -.052, 1.300), (.118, .088, .070), .04)
        for x in (1, -1): f.ell((x * (A[0] - .015), .015, 1.375), (.060, .060, .075), .04)      # slack beneath the arm
    s = shell(sex, out, 800 if M else 790, keep2, col=BLUE, more=more); q = s.p; X = np.abs(q[:, 0])
    dye(s, PALE, .75 * ss(1.28, 1.52, q[:, 2]) * ss(.02, .06, q[:, 2] - 1.3)); dye(s, DEEP_, .42 * ss(1.16, 1.00, q[:, 2])); streaks(s, PALE, 4, 2, 34, .42, .12, .45); dye(s, DEEP_, .30 * ss(.03, .0, np.abs(X - A[0] - .012)) * ss(1.30, 1.34, q[:, 2]))
    P = [s]; W = [wear(m, s)]; f = field(sex, False); out_ = shell_field(sex, out, more)
    G = lambda F, p: unit(np.array([F.at((p + e)[None])[0] - F.at((p - e)[None])[0] for e in np.eye(3) * .008]))
    def onto(p, d, F=None):
        F = F or out_; p = np.array(p, float)
        for _ in range(9): p = p + G(F, p) * (d - F.at(p[None])[0])
        return p
    T_ = s.p[s.f]; fn = unit(np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0])); BC = np.array([(a, b, 6 - a - b) for a in range(7) for b in range(7 - a)]) / 6; SP = np.einsum('kc,tcd->tkd', BC, T_).reshape(-1, 3); SN = np.repeat(fn, len(BC), 0)
    def above(p, h):      # at least h over the cloth as it really lies (its triangles are coarse)
        p = np.array(p, float)
        for _ in range(3): i = int(((SP - p) ** 2).sum(1).argmin()); e = (p - SP[i]) @ SN[i]; p = p + SN[i] * max(h - e, 0)
        return p
    def put(o): P.append(o); W.append(wear(m, o))
    # rolled sleeves
    for x in (1, -1):
        r = B_ring(sex, x, xe); o = at(turn([(r[1] + .006, -.040), (r[1] + .021, -.031), (r[1] + .021, .004), (r[1] - .012, .006)], 10, CREAM, bump=lambda a, z: .03 * np.sin(a * 3 + z * 60)), r[0] * V(x, 1, 1), (0, 90 * x, 0)); dye(o, '#e9c98e', .8 * ss(.010, .004, np.abs((o.p[:, 0] * x - xe) + .030))); put(o)
    # the neck: a collar that lies down, bound edges, laces
    n = 13; U = np.linspace(-1, 1, n); net = []
    for u in U:
        a = math.radians(u * 152); d = V(math.sin(a), math.cos(a), 0); c = V(0, .014, 1.518 + .018 * math.cos(a) + (.050 if M else .008) * math.sin(a) ** 2); z0 = c[2] - .030 * ss(.55, 1, abs(u))
        t = np.linspace(.02, .16, 90); L = np.array([f.at((V(0, .014, z0) + d * k)[None])[0] for k in t]); i = int(np.argmax(L > .006)); k = V(0, .014, z0) + d * t[i]
        ridge = above(k + d * .010 + V(0, 0, .012), .012); w = lerp(.036, .058, abs(u) ** 2); e = above(onto(k + d * w + V(0, 0, -.018), .006), .007); mid = above((ridge + e) / 2, .013); net.append([k + V(0, 0, -.022) - d * .002, ridge, mid, e])
    net = np.array(net)
    for _ in range(2): net[1:-1] = net[1:-1] * .5 + (net[:-2] + net[2:]) * .25
    for q_ in net:
        for i_, h_ in ((1, .009), (2, .010), (3, .006)): q_[i_] = above(q_[i_], h_)
    co = cloth(net, CREAM, .004); put(co)
    edge = lambda x, z: above(onto((x * (max(z - tip, 0) * wide + .003), -.10, z), .003), .003); top = 1.462 if M else 1.470
    for x in (1, -1): put(lock([edge(x, z) for z in np.linspace(top + .012, tip - .004, 4)], [.0095] * 4, [.0035] * 4, lambda p: G(out_, p), CREAM, None, 4, .1, 4))
    zs = np.linspace(tip + .020, top - .012, 3)
    for i in range(2):
        for x in (1, -1): a, b = edge(x * 1.0, zs[i]) + V(x * .006, -.005, 0), edge(-x * 1.0, zs[i + 1]) + V(-x * .006, -.005, 0); put(pipe([a, (a + b) / 2 + V(0, -.004, 0), b], .0034, 4, 2, OCHRE, ends=(None, None)))
    k = edge(1, zs[0]) * V(0, 1, 1) + V(0, -.012, -.022)
    for x, dz in ((1, -.075), (-1, -.090)): put(pipe([k, above(k + V(x * .020, 0, -.030), .006), above(k + V(x * .026, 0, dz), .007)], [.0034, .0034, .0046], 4, 3, OCHRE, ends=(None, None)))
    # a patch of his breeches, by himself
    c = onto((-.082 if M else -.072, -.115, 1.175), .0045); g = G(out_, c); h = unit(np.cross(V(.12, 0, 1), g)); v = np.cross(g, h); N_ = np.array([[above(onto(c + h * a * .040 + v * b * .036, .0055), .0045) for b in (-1, 1 + .1 * a)] for a in (-1, 0, 1)]); pa = cloth(N_[::-1], OCHRE, .003); put(pa)
    for a, b, l in ((-1, -.3, 0), (-1, .55, 0), (1, .2, 0), (1, -.6, 0), (-.3, 1, 1), (.5, 1, 1), (.1, -1, 1)):
        p = c + h * a * .040 + v * b * .036; e = (v if l else h) * .010; put(lock([above(onto(p - e, .0085), .0075), above(onto(p + e, .0085), .0075)], [.0028] * 2, [.0016] * 2, g, CREAM, None, 1, 0, 3))
    o = fuse(P); finish(o, ao=.75, reach=.07, ground=None); print('   shirt', sex, [len(p.f) for p in P[:4]], len(o.f)); return o, np.concatenate(W, 1)
def shell_field(sex, out, more):
    f = field(sex); g = f.grid(); f.d = (f.d - out(*g[1:])).astype(np.float32); more(f); return f
def B_ring(sex, x, xe):
    q = ring(sex, 'LeftArm', .8); return V(xe, q['at'][1], q['at'][2]), q['r'] + .012
