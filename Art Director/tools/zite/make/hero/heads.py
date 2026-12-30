"""Heads for people: four men, four women, and as many more as one likes (a folk maker may call head(dict(...))).
    h = head('m', 1)     {'face': Skin (skin, multiplied by the skin's colour), 'eyes': whites, pupils, lashes, teeth (never dyed), 'iris': light grey (multiplied by the eyes' colour), 'brows': cream (multiplied by the hair's colour), 'f': its Field}
    head('m', dict(jaw=.07, ...)) one of your own: whatever is not said is as in BASE_M or BASE_F
All share the skull above the ears (B.HEAD), so that every hair and helmet fits all. Chin about z 1.55, eyes 1.672, crown 1.828. z up, face to -y."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *
COM = dict(cheekz=1.632, bonez=1.650, wide=.071, jaw=.053, jawz=1.606, jawr=.023, chin=(.025, -.083, 1.565, .021), cheek=.35, bone=.5, ridge=.5, brow_y=0.0,
    nose=dict(top=1.692, tip=1.632, out=-.124, w=.0125, bridge=.0085, wing=.0095, hump=0.0, up=0.0),
    mouth=dict(z=1.5965, w=.0280, up=.0055, low=.0074, smile=.0040, skew=0.0, full=1.0, open=0.0),
    eye=dict(x=.0365, z=1.672, y=-.0695, r=.0260, hw=.0232, hu=.0138, hl=.0116, slant=.0018, peak=.10, iris=.0148, lash=.0026, flick=0.0),
    brow=dict(z=1.7030, arch=.006, peak=.35, drop=.002, w=.0062, inner=.012, outer=.066, tail=.35, tilt=0.0, thick=.0032, skew=0.0),
    ear=1.0, lip='#d98a7c', blush=.5, freckles=0, age=0.0, stubble=0.0, lids=.35)
BASE_M = {**COM, 'jaw': .0440, 'jawz': 1.6120, 'jawr': .0195, 'chin': (.0205, -.0860, 1.5610, .0200), 'cheekz': 1.641, 'bonez': 1.6570, 'wide': .0705, 'bone': .8}
BASE_F = {**COM, 'wide': .068, 'jaw': .046, 'jawz': 1.610, 'jawr': .022, 'chin': (.017, -.082, 1.569, .018), 'cheek': .7, 'bone': .5, 'ridge': .0, 'lip': '#dc7470', 'blush': .7, 'ear': .86,
    'nose': dict(top=1.690, tip=1.6345, out=-.1175, w=.0100, bridge=.0065, wing=.0072, hump=0.0, up=.004), 'mouth': dict(z=1.5975, w=.0245, up=.0062, low=.0084, smile=.0040, skew=0.0, full=1.25, open=0.0),
    'eye': dict(x=.0375, z=1.672, y=-.0685, r=.0270, hw=.0250, hu=.0163, hl=.0122, slant=.0032, peak=.15, iris=.0162, lash=.0036, flick=.006),
    'brow': dict(z=1.7070, arch=.0075, peak=.45, drop=.002, w=.0038, inner=.013, outer=.064, tail=.25, tilt=0.0, thick=.0022, skew=0.0)}
MEN = {      # 1 the young one with the open face; 2 the old hand: broad, weathered, a broken nose; 3 lean and sharp, one brow up; 4 round and warm
    1: dict(),
    2: dict(wide=.0735, jaw=.0510, jawz=1.6060, jawr=.0225, chin=(.0275, -.0860, 1.5610, .0220), cheek=.35, bone=.8, ridge=1.6, age=1.0, stubble=.35, nose=dict(w=.0150, bridge=.0105, wing=.0108, hump=.006, out=-.126, tip=1.629), mouth=dict(w=.0290, up=.0038, low=.0060, smile=.0015, full=.8), eye=dict(hw=.0212, hu=.0098, hl=.0100, slant=-.0012, iris=.0128, lash=.0022), brow=dict(z=1.6985, w=.0078, arch=.004, tilt=-.003, thick=.0045, tail=.5), blush=.45, lip='#c98174'),
    3: dict(wide=.0675, jaw=.0415, jawz=1.6110, jawr=.0180, chin=(.0180, -.0870, 1.5580, .0195), cheek=.0, bone=1.0, ridge=.8, nose=dict(w=.0108, bridge=.0078, wing=.0084, hump=.0045, out=-.130, tip=1.627), mouth=dict(w=.0280, up=.0046, low=.0064, smile=.0030, skew=.0022, full=.85), eye=dict(hw=.0225, hu=.0105, hl=.0098, slant=.0038, iris=.0132, peak=.25), brow=dict(z=1.7015, w=.0052, arch=.0065, tilt=.006, skew=.0022, peak=.5), blush=.3),
    4: dict(wide=.0765, jaw=.0505, jawz=1.6080, jawr=.0235, chin=(.0225, -.0845, 1.5630, .0205), cheek=.9, bone=.4, ridge=.3, nose=dict(w=.0158, bridge=.0098, wing=.0125, out=-.121, tip=1.633, up=.002), mouth=dict(w=.0300, up=.0072, low=.0092, smile=.0050, full=1.35), eye=dict(hw=.0225, hu=.0138, hl=.0112, slant=.0006, iris=.0146), brow=dict(z=1.7060, w=.0066, arch=.0075, tilt=.001), blush=.7, lip='#c9786e', ear=1.08)}
WOMEN = {    # 1 the young one, eyes wide; 2 strong, square, brows straight; 3 older, fine and long; 4 round, freckled, a broad smile
    1: dict(),
    2: dict(wide=.071, jaw=.054, jawz=1.603, jawr=.022, chin=(.022, -.083, 1.566, .019), cheek=.4, bone=.9, ridge=.3, nose=dict(w=.0112, bridge=.0078, wing=.0080, out=-.1215, tip=1.632, up=.001), mouth=dict(w=.0262, up=.0060, low=.0084, smile=.0020, full=1.2), eye=dict(hw=.0232, hu=.0132, hl=.0108, slant=.0034, iris=.0142), brow=dict(z=1.7030, w=.0050, arch=.0050, tilt=.004, thick=.0028, tail=.35), blush=.5, lip='#cc7468'),
    3: dict(wide=.065, jaw=.044, jawz=1.606, jawr=.020, chin=(.016, -.084, 1.563, .018), cheek=.15, bone=1.0, age=.55, nose=dict(w=.0098, bridge=.0068, wing=.0070, hump=.0028, out=-.1235, tip=1.630), mouth=dict(w=.0255, up=.0050, low=.0068, smile=.0026, full=1.0), eye=dict(hw=.0236, hu=.0126, hl=.0104, slant=.0040, iris=.0140, flick=.007), brow=dict(z=1.7075, w=.0034, arch=.0095, peak=.55, tilt=.002), blush=.45, lip='#c05c68', lids=.7),
    4: dict(wide=.075, jaw=.052, jawz=1.606, jawr=.026, chin=(.018, -.080, 1.570, .019), cheek=1.2, bone=.2, nose=dict(w=.0122, bridge=.0072, wing=.0094, out=-.1165, tip=1.637, up=.004), mouth=dict(w=.0290, up=.0066, low=.0090, smile=.0062, full=1.3), eye=dict(hw=.0228, hu=.0162, hl=.0112, slant=.0010, iris=.0154), brow=dict(z=1.7085, w=.0042, arch=.0085, peak=.4), blush=1.0, freckles=26, lip='#dc7a68')}
def want(sex, i):
    b = BASE_M if sex == 'm' else BASE_F; d = (MEN if sex == 'm' else WOMEN)[i] if isinstance(i, int) else i
    o = {**{k: dict(v) if isinstance(v, dict) else v for k, v in b.items()}, **{k: {**b[k], **v} if isinstance(b.get(k), dict) else v for k, v in d.items()}}
    E = o['eye']; E.update({k: E[k] * 1.10 for k in ('hw', 'hu', 'hl', 'iris')}, r=E['r'] * 1.08, y=E['y'] + E['r'] * .08, x=E['x'] + .0012); o['brow']['z'] += .0014; return o      # a storybook's eyes: a tenth larger than they are written above
# ---------------------------------------------------------------- lines on the face, seen from before: all of them heights over x
def lid(E, x, up=True):
    """the lid's edge over x (its own side turned to +x)"""
    u = np.clip((x - E['x']) / E['hw'], -1.2, 1.2); base = E['z'] + E['slant'] * u; p = E['peak'] * (1 if up else 1.6); v = np.where(u < p, (u - p) / (1 + p), (u - p) / (1 - p)); s = 1 - np.abs(v) ** (2.1 if up else 2.3); return base + (E['hu'] if up else -E['hl']) * s
def mouth_z(M, x): u = np.clip(x / M['w'], -1.5, 1.5); return M['z'] + M['smile'] * (np.abs(u) ** 1.8) + M['skew'] * u - .0012 * np.exp(-(u / .22) ** 2)
def brow_z(B_, x, sd=1): u = (x - B_['inner']) / (B_['outer'] - B_['inner']); p = B_['peak'] + .15; return B_['z'] + B_['skew'] * sd + B_['tilt'] * (u - .5) + B_['arch'] * (1 - np.abs((u - p) / np.where(u < p, p, 1.25 - p)) ** 2) - B_['drop']
def front(f, x, z, lo=-.16):
    """y of the skin seen from before"""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); ys = np.arange(lo, .02, .0012); P = np.stack([np.repeat(x.ravel(), len(ys)), np.tile(ys, x.size), np.repeat(z.ravel(), len(ys))], 1); d = f.at(P).reshape(x.size, len(ys)); i = np.maximum((d < 0).argmax(1), 1); a, b = d[np.arange(x.size), i - 1], d[np.arange(x.size), i]; return (ys[i - 1] + .0012 * a / np.maximum(a - b, 1e-9)).reshape(x.shape)
def patch(f, lo, hi, inside, out, tris, col, vox=.0011, deep=.0030, k=0.0):
    """a thin thing that hugs the skin: where inside(X, Y, Z) < 0 (metres), `out` metres proud of it (a number or a function)"""
    g = Field(lo, hi, vox); X, Y, Z = np.meshgrid(*g.ax, indexing='ij'); d = f.at(np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)).reshape(X.shape); o = out(X, Y, Z) if callable(out) else out; I = inside(X, Y, Z); g.d = np.maximum(np.maximum(-smin(-(d - o), -I, k) if k else np.maximum(d - o, I), -(d + deep)), 0 * X - 1).astype(np.float32); g.far = .3; s = g.mesh(tris); s.relax(1, .3); return paint_(s, col)
def grad(f, p, e=.0024): return unit(np.stack([f.at(p + np.eye(3)[i] * e) - f.at(p - np.eye(3)[i] * e) for i in range(3)], 1))
def head_field(P, vox=.0023):
    f = Field((-.122, -.165, 1.505), (.122, .150, 1.850), vox); N, M, E, C_ = P['nose'], P['mouth'], P['eye'], P['chin']; w = P['wide']
    f.ell((0, .022, 1.722), (.0885, .1060, .1050)); f.ell((0, -.010, 1.722), (.080, .092, .084), .03)      # the skull, the brow
    f.ell((0, -.018, 1.652), (w, .077, .092), .040); jx = P['jaw']
    for x in (1, -1):
        f.chain([(x * (jx + .002), .020, 1.655), (x * jx, .006, P['jawz']), (x * lerp(jx, C_[0], .62), lerp(.006, C_[1] + .012, .62), lerp(P['jawz'], C_[2], .72)), (x * C_[0] * .55, C_[1] + .010, C_[2] + .002)], [.016, P['jawr'] * .85, P['jawr'] * .95, C_[3] * .9], .036)
        f.ell((x * .038, -.064, 1.618), (.027, .022 * (.7 + .6 * P['cheek']), .029), .028); f.ell((x * (w - .024), -.022, P['cheekz']), (.018 + .012 * P['cheek'], .044, .034), .030)
    f.ell((0, C_[1], C_[2]), (C_[0], .021, C_[3]), .022); f.ell((0, -.079, M['z'] + .001), (.034, .024, .023), .026)      # chin; the mound the mouth lies on
    f.smooth(13)
    for x in (1, -1):
        if P['bone']: f.ell((x * (w - .019), -.055, P['bonez']), (.022, .020 + .006 * P['bone'], .014 + .003 * P['bone']), .026)
        f.limb((x * .008, -.0905 - .004 * P['ridge'], 1.7010), (x * .058, -.0720 - .004 * P['ridge'], 1.7040), .0100, .0095, .020)
        f.ell((x * .039, -.115, 1.677), (.0260, .022, .0175), .020, cut=True)      # the socket
    f.smooth(4)
    # the nose
    f.chain([(0, -.080, N['top'] - .002), (0, -.084, lerp(N['top'], N['tip'], .5)), (0, -.090, N['tip'] + .004)], [.0125, .0150, .0130], .014)      # the root of the nose, so that it stands on the face
    f.chain([(0, -.088, N['top']), (0, -.099 - N['hump'], lerp(N['top'], N['tip'], .45)), (0, N['out'] + .006, N['tip'] + N['up'] * .3)], [N['bridge'], N['bridge'] * 1.12, N['w'] * .86], .012)
    f.ell((0, N['out'] + N['w'] * .55, N['tip'] + N['up']), (N['w'], N['w'] * .95, N['w'] * .88), .006)
    for x in (1, -1): f.ell((x * (N['w'] * .92), N['out'] + .0185, N['tip'] - .0030 + N['up'] * .5), (N['wing'], N['wing'] * 1.35, N['wing'] * .92), .005); f.ell((x * N['w'] * .60, N['out'] + .0145, N['tip'] - N['w'] * .80 + N['up'] * .5), (.0036, .0060, .0040), .002, cut=True)
    # lips
    y0 = lambda x, z: float(front(f, x, z)); q = [y0(x, M['z']) for x in (0, .5 * M['w'], .85 * M['w'])]; mz = lambda u: float(mouth_z(M, u * M['w'])); F_ = M['full']
    for x in (1, -1):
        f.chain([(x * .0035, q[0] - .0002, mz(0) + M['up'] * .55), (x * .5 * M['w'], q[1] + .0006, mz(.5) + M['up'] * .38), (x * .95 * M['w'], q[2] + .0020, mz(.95) + .0005)], [.0050 * F_, .0040 * F_, .0016], .0035)
        f.chain([(0, q[0] + .0004, mz(0) - M['low'] * .55), (x * .45 * M['w'], q[1] + .0008, mz(.45) - M['low'] * .45), (x * .90 * M['w'], q[2] + .0022, mz(.9) - .0010)], [.0062 * F_, .0052 * F_, .0016], .0035)
    f.push(lambda X, Y, Z: -.0042 * np.exp(-((Z - mouth_z(M, X)) / .0017) ** 2) * ss(M['w'] * 1.12, M['w'] * .92, np.abs(X)) * ss(-.03, -.05, Y) - .0022 * np.exp(-((np.abs(X) - M['w'] * 1.10) ** 2 + (Z - float(mouth_z(M, M['w']))) ** 2) / .0045 ** 2) * ss(-.03, -.05, Y), (-.05, -.165, M['z'] - .03), (.05, -.02, M['z'] + .03))
    if P['age']: 
        a = P['age']; f.push(lambda X, Y, Z: -.0030 * a * np.exp(-((np.abs(X) - .018 - (1.636 - Z) * .42) / .0040) ** 2) * ss(1.640, 1.630, Z) * ss(1.592, 1.604, Z) * ss(-.03, -.05, Y) - .0016 * a * (np.exp(-((Z - 1.738) / .0032) ** 2) + np.exp(-((Z - 1.752) / .0032) ** 2)) * ss(.045, .03, np.abs(X)) * ss(-.03, -.05, Y), (-.07, -.165, 1.58), (.07, -.02, 1.77))
    # lids: a ball of skin over the eye, an almond cut out of it
    for x in (1, -1):
        c = (x * E['x'], E['y'], E['z']); f.ell(c, (E['r'] + .0036,) * 3, .007)
        def almond(X, Y, Z, x=x): a = X * x; return np.maximum(np.maximum(Z - lid(E, a), lid(E, a, False) - Z) * .86, np.maximum(np.abs(a - E['x']) - E['hw'], Y - E['y'] - .004))
        f.put(almond, (x * E['x'] - .03, -.165, E['z'] - .03), (x * E['x'] + .03, E['y'], E['z'] + .03), .0012, True)
        f.push(lambda X, Y, Z: -.0014 * np.exp(-((Z - lid(E, X * x) - .0058) / .0020) ** 2) * ss(E['hw'] * .95, E['hw'] * .6, np.abs(X * x - E['x'])), (x * E['x'] - .03, -.165, E['z'] - .01), (x * E['x'] + .03, E['y'] + .01, E['z'] + .035))      # the fold over the lid
        # ears
        e = P['ear']; T = R(-12, 0, -x * 22); f.ell((x * .0905, .026, 1.664), np.array([.0085, .0205, .0320]) * e, .006, T); f.ell((x * .0970, .021, 1.667), np.array([.0070, .0120, .0210]) * e, .004, T, cut=True); f.ell((x * .0900, .017, 1.640), np.array([.0070, .0095, .0110]) * e, .005)
    f.halve(2, 1.515, 1); return f
def ball_cap(c, r, d, a0, a1, rings, n, col):
    """part of a ball round the direction d from the angle a0 to a1 (radians)"""
    d = unit(d); x = unit(np.cross(d, (0, 0, 1))); x = x if x[0] > 0 else -x; u = np.cross(x, d); u = u if u[2] > 0 else -u; T = np.linspace(a0, a1, rings + 1); p = np.array([np.asarray(c) + r * (d * math.cos(t) + (x * math.cos(g) + u * math.sin(g)) * math.sin(t)) for t in T for g in np.arange(n) / n * TAU]); f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(rings) for j in range(n)]; s = Skin.of(p, f); s.n = unit(s.p - np.asarray(c)); 
    a = s.p[s.f]; nn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); bad = (nn * (a.mean(1) - np.asarray(c))).sum(1) < 0; s.f[bad] = s.f[bad][:, ::-1]; return paint_(s, col)
def eyes(P, f):
    E = P['eye']; W_, I = [], []
    for x in (1, -1):
        c = V(x * E['x'], E['y'], E['z']); r = E['r']; d = unit(V(-x * .035, -1, -.02)); aI = math.asin(E['iris'] / r)
        w = ball_cap(c, r, d, aI * .6, 1.25, 5, 16, '#fbf8ff'); dye(w, '#9a8fc4', ss(E['z'] + E['hu'] * .15, E['z'] + E['hu'] * 1.0, w.p[:, 2]) * .75); dye(w, '#f2b8b0', ss(E['hw'] * .72, E['hw'] * 1.0, np.abs(w.p[:, 0] - c[0])) * .35); W_.append(w)
        i_ = ball_cap(c, r + .0004, d, aI * .30, aI, 4, 18, '#d8d8e2'); q = (i_.p - c); z = q[:, 2] / E['iris']; rad = np.arccos(np.clip(unit(q) @ d, -1, 1)) / aI; dye(i_, '#ffffff', ss(.25, -.75, z) * ss(1.0, .75, rad)); dye(i_, '#8c8a9c', ss(.0, .9, z) * .75); dye(i_, '#5c5870', ss(.84, .98, rad) * .95); i_.a = 1 - .30 * ss(.9, .6, rad) * ss(.3, -.4, z); I.append(i_)
        W_.append(ball_cap(c, r + .0009, d, 0, aI * .47, 2, 14, '#1c1430'))
        g = unit(d + V(-.26, 0, .27)); s = ball_cap(c, r + .0014, g, 0, .125, 1, 9, '#ffffff'); s.a[:] = .35; W_.append(s); g = unit(d + V(.20, 0, -.25)); s = ball_cap(c, r + .0014, g, 0, .060, 1, 7, '#ffffff'); s.a[:] = .6; W_.append(s)
        # the lash line: rides on the lid's upper edge, thicker outward
        n = 11; u = np.linspace(-1.0, 1.0, n); L = E['lash']; X = E['x'] + u * E['hw']; Z = lid(E, X); p = []
        for h, o in ((-.0004, .0030), (-.0002, .0052), (1, .0046), (1, .0030)):
            th = L * (.35 + .65 * ss(-1, .3, u)) * ss(1.25, .8, u) if h == 1 else np.full(n, h); xx = X + (E['flick'] * ss(.62, 1.0, u) * .8 if E['flick'] else 0); zz = Z + th + (E['flick'] * ss(.60, 1.0, u) * .62 if E['flick'] else 0); R_ = np.sqrt(np.maximum((r + o) ** 2 - (xx - E['x']) ** 2 - (zz - E['z']) ** 2, 1e-8)); p.append(np.stack([x * xx, E['y'] - R_, zz], 1))
        p = np.array(p); k = [(a * n + b, a * n + b + 1, ((a + 1) % 4) * n + b + 1, ((a + 1) % 4) * n + b) for a in range(4) for b in range(n - 1)]; W_.append(paint_(Skin.of(p.reshape(-1, 3), k), '#3a2238'))
        Zl = lid(E, X, False); p = [np.stack([x * X, E['y'] - np.sqrt(np.maximum((r + .0038) ** 2 - (X - E['x']) ** 2 - (Zl + dz - E['z']) ** 2, 1e-8)), Zl + dz * ss(-.55, .35, u)], 1)[2:] for dz in (.0004, -.0011)]; p = np.array(p); m = p.shape[1]; W_.append(paint_(Skin.of(p.reshape(-1, 3), [(b, b + 1, m + b + 1, m + b) for b in range(m - 1)]), '#8a5560'))
    return fuse(W_), fuse(I)
def brows(P, f):
    B_ = P['brow']; o = []
    for x in (1, -1):
        def ins(X, Y, Z): a = X * x; u = (a - B_['inner']) / (B_['outer'] - B_['inner']); h = B_['w'] * (ss(-.08, .10, u) * .92 + .08) * lerp(1, B_['tail'], ss(.45, 1.0, u)); return np.maximum((np.abs(Z - brow_z(B_, a, x)) - h) * .9, np.maximum(-u, u - 1) * (B_['outer'] - B_['inner']))
        t = B_['thick']; zc = B_['z']; a, b = sorted((x * (B_['inner'] - .006), x * (B_['outer'] + .008))); s = patch(f, (a, -.135, zc - .022), (b, -.02, zc + .026), ins, lambda X, Y, Z: t * (1 - .5 * ss(.5, 1, (X * x - B_['inner']) / (B_['outer'] - B_['inner']))), 130, '#e6dccb', .0013, .002, .0012); o.append(s)
    s = fuse(o); q = s.p; dye(s, '#a89a94', ss(.45, .62, noise(np.abs(q[:, 0]) * 260 + q[:, 2] * 160, q[:, 2] * 60, 3)) * .5); return s
def soft(s, a, n=3):
    """a value on the corners run together with its neighbours'"""
    E_ = np.concatenate([s.f[:, [0, 1]], s.f[:, [1, 2]], s.f[:, [2, 0]]]); E_ = np.concatenate([E_, E_[:, ::-1]]); d = np.bincount(E_[:, 0], minlength=len(s.p)).astype(float)
    for _ in range(n): a = .4 * a + .6 * np.stack([np.bincount(E_[:, 0], a[E_[:, 1], i], len(s.p)) for i in range(a.shape[1])], 1) / np.maximum(d, 1)[:, None]
    return a
def finish_soft(s, n=3, **how): c = lab(s.c); finish(s, **how); s.c = unlab(c + soft(s, lab(s.c) - c, n)); return s
def head(sex='m', i=1, tris=2700):
    P = want(sex, i); f = head_field(P); E, M, N = P['eye'], P['mouth'], P['nose']; g = Field.__new__(Field); g.__dict__ = {**f.__dict__, 'd': f.d.copy()}
    s = thinned(f, tris, [((E['x'], -.095, E['z']), .026, .055, 1.7), ((-E['x'], -.095, E['z']), .026, .055, 1.7), ((0, -.10, M['z'] + .004), .026, .055, 1.9), ((0, -.11, N['tip']), .016, .04, 1.4)]); s.paint(C(BASE)); s.n = grad(f, s.p); q = s.p; X, Y, Z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; near = lambda c, r: np.exp(-(((np.stack([X, Y, Z], 1) - c) / r) ** 2).sum(1))
    dye(s, '#ef8f7c', P['blush'] * .62 * near((.050, -.075, 1.634), (.022, .05, .017))); dye(s, '#ef8f7c', .50 * near((0, N['out'], N['tip']), (.014, .016, .012))); dye(s, '#ea8d80', .55 * near((.095, .02, 1.665), (.012, .03, .035))); dye(s, '#f2a48c', .22 * near((0, -.08, C_z(P)), (.022, .03, .012)))
    dye(s, '#d58a90', P['lids'] * ss(E['hw'] * 1.15, E['hw'] * .85, np.abs(X - E['x'])) * ss(lid(E, X) + .009, lid(E, X) + .004, Z) * ss(lid(E, X) - .002, lid(E, X), Z) * ss(-.05, -.07, Y)); dye(s, '#d89a9c', .30 * near((E['x'], -.092, E['z'] - E['hl'] - .006), (.018, .02, .0045)))
    if P['stubble']: dye(s, '#a88a92', P['stubble'] * ss(1.628, 1.606, Z + .25 * np.maximum(0, .05 - X) * 0) * ss(.045, .0, Y) * (1 - near((0, -.10, M['z']), (.026, .05, .011))))
    if P['age']: dye(s, '#c98a88', .5 * P['age'] * np.exp(-((X - .018 - (1.636 - Z) * .42) / .0045) ** 2) * ss(1.642, 1.630, Z) * ss(1.590, 1.604, Z) * ss(-.03, -.05, Y))
    dye(s, '#c4857c', .55 * ss(-.35, -.80, s.n[:, 2]) * ss(1.625, 1.605, Z) * ss(.06, .02, Y))      # the shade beneath the jaw
    dye(s, '#8a4a50', near((N['w'] * .60, N['out'] + .0135, N['tip'] - N['w'] * .78 + N['up'] * .5), (.0042, .007, .0040)) * .95)
    finish_soft(s, 4, ao=.50, reach=.030, edge=.18, sun=.25, low=.30, brush=.25, ground=None)
    # lips and the line between them, each a skin of its own so that their edges are clean
    mz = lambda X: mouth_z(M, X); u = lambda X: np.clip(np.abs(X) / M['w'], 0, 1.3)
    upz = lambda X: mz(X) + M['up'] * (1 - u(X) ** 2.2) * (1 - .20 * np.exp(-(X / .0030) ** 2) + .10 * np.exp(-((np.abs(X) - .0065) / .0040) ** 2)); loz = lambda X: mz(X) - M['low'] * (1 - u(X) ** 2.4)
    lo, hi = (-M['w'] - .006, -.135, M['z'] - .018), (M['w'] + .006, -.045, M['z'] + .020)
    lips = patch(f, lo, hi, lambda X, Y, Z: np.maximum(np.maximum(Z - upz(X), loz(X) - Z) * .85, np.abs(X) - M['w'] * .985), .0005, 300, P['lip'], .0010, .002); z = lips.p; dye(lips, '#a83a50', ss(.0, .0045, z[:, 2] - mz(z[:, 0])) * .35 + .35 * np.exp(-((z[:, 2] - mz(z[:, 0])) / .0016) ** 2)); dye(lips, '#ffc0b0', np.exp(-((z[:, 2] - mz(z[:, 0]) + M['low'] * .55) / .0018) ** 2 - (z[:, 0] / (M['w'] * .45)) ** 2) * .55); lips.n = grad(f, lips.p, .0016)
    xx, zz = q[:, 0], q[:, 2]; ins = np.minimum(np.minimum(upz(xx) - zz, zz - loz(xx)), (M['w'] * .97 - np.abs(xx))); s.p = s.p - s.n * (ss(-.0004, .0010, ins) * ss(-.05, -.06, q[:, 1]) * .0026)[:, None]
    line = patch(f, lo, hi, lambda X, Y, Z: np.maximum(np.abs(Z - mz(X)) - .00135 * (1.05 - .50 * u(X) ** 2), np.abs(X) - M['w'] * 1.05), .0017, 120, '#5a2438', .0008, .002)
    sk = [s, lips, line]
    if P['freckles']:
        r = rng(3); 
        for _ in range(P['freckles']):
            a = r.uniform(.012, .062) * r.choice([-1, 1]); b = 1.640 + r.normal(0, .008) - .1 * max(0, abs(a) - .05); y = float(front(f, a, b)); n = grad(f, np.array([[a, y, b]]))[0]; k = r.uniform(.0011, .0019); T = aim(n); sk.append(paint_(Skin([V(a, y, b) + n * .0004 + T @ V(math.cos(t) * k, math.sin(t) * k, 0) for t in np.arange(5) / 5 * TAU], [(0, 1, 2), (0, 2, 3), (0, 3, 4)]), '#cf8a6c'))
    W_, I = eyes(P, f); br = brows(P, f); finish(br, ao=0, edge=.3, sun=.3, low=.3, ground=None); return dict(face=fuse(sk), eyes=W_, iris=I, brows=br, f=f, P=P)
def C_z(P): return P['chin'][2]
