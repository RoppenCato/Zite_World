"""frost_wraith: she danced on the lake the night it froze. Torn veils in which the aurora hangs, no legs; her red slippers swing at her belt. Arms and fingers too long, a white mask with rose cheeks that smiles a little and never moves, until she wails: then it opens down the middle.   frost_wraith.py out.glb"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cold import *
OUT = args()[0]; g = rng(21); HC = V(0, -.02, 1.86); SK, SZ = 6, (1.02, .70, .36, .02); VEIL = ('#ffd9ef', '#c79bff', '#6f7dff', '#3fd0ff', '#5dffc0')
B = {'root': (None, (0, 0, 0)), 'hips': ('root', (0, 0, 1.04), (0, 0, 1.18), .08), 'waist': ('hips', (0, 0, 1.20), (0, 0, 1.38), .08), 'chest': ('waist', (0, 0, 1.40), (0, 0, 1.62), .10), 'neck': ('chest', (0, .01, 1.64), (0, 0, 1.74), .04), 'head': ('neck', (0, 0, 1.76), (0, 0, 2.04), .12), 'maskL': ('head', (.135, -.06, 1.86), (.02, -.2, 1.86), .02), 'maskR': ('head', (-.135, -.06, 1.86), (-.02, -.2, 1.86), .02), 'crown': ('head', (0, 0, 2.03), (0, 0, 2.2), .05), 'light': ('head', (0, -.02, 1.86), (0, -.2, 1.86), .02), 'slip': ('hips', (.105, -.115, 1.045), (.16, -.20, .75), .03)}
for i, z in enumerate((2.0, 1.72, 1.42, 1.12)): B['v%d' % i] = ('head' if i == 0 else 'v%d' % (i - 1), (0, .12 + .07 * i, z), (0, .19 + .07 * i, z - .28), .05)
for x, s in ((1, 'Left'), (-1, 'Right')):
    B[s + 'Arm'] = ('chest', (.155 * x, .0, 1.55), (.58 * x, 0, 1.55), .03); B[s + 'ForeArm'] = (s + 'Arm', (.60 * x, .0, 1.55), (.98 * x, 0, 1.55), .025); B[s + 'Hand'] = (s + 'ForeArm', (1.00 * x, .0, 1.55), (1.30 * x, 0, 1.55), .02)
    for i, z in enumerate((1.53, 1.21, .89)): B['%s%d' % ('sl' if x > 0 else 'sr', i)] = (s + 'ForeArm' if i == 0 else '%s%d' % ('sl' if x > 0 else 'sr', i - 1), (.84 * x, .0, z), (.84 * x, .0, z - .30), .03)
AN = [TAU * (i + .5) / SK for i in range(SK)]; RAD = lambda z: .105 + .34 * np.clip((1.02 - z) / 1.0, 0, 1) ** 1.25; DIR = lambda a: V(math.sin(a), -math.cos(a), 0)
for i, a in enumerate(AN):
    for j in range(3): B['k%d%d' % (i, j)] = ('hips' if j == 0 else 'k%d%d' % (i, j - 1), DIR(a) * RAD(SZ[j]) + V(0, 0, SZ[j]), DIR(a) * RAD(SZ[j + 1]) + V(0, 0, SZ[j + 1]), .05)
r = Rig(B); parts = []; r.noskin = set(getattr(r, 'noskin', set()))
def skw(s):
    """veils of the skirt: between two chains by the angle, along them by the height"""
    p = s.p; a = np.arctan2(p[:, 0], -p[:, 1]) % TAU; x = (a / TAU * SK - .5) % SK; i0 = np.floor(x).astype(int) % SK; f = x - np.floor(x); f = f * f * (3 - 2 * f); i1 = (i0 + 1) % SK; t = np.clip((1.02 - p[:, 2]) / 1.0, 0, 1) * 3; y = np.clip(t - .5, 0, 2); j0 = np.minimum(np.floor(y).astype(int), 1); h = y - j0; W = np.zeros((len(r.order), len(p))); I = np.arange(len(p)); top = np.clip(1 - t / .5, 0, 1); ix = np.array([[r.ix('k%d%d' % (i, j)) for j in range(3)] for i in range(SK)])
    for ii, wi in ((i0, 1 - f), (i1, f)):
        for jj, wj in ((j0, 1 - h), (j0 + 1, h)): np.add.at(W, (ix[ii, jj], I), wi * wj * (1 - top))
    W[r.ix('hips')] += top; return W
def veil(net, cols=VEIL, th=.007, t=None, a=(.80, .28), back=True):
    """a net [down, across, 3] as a thin veil in which the aurora hangs"""
    P = np.asarray(net, float); m, n = P.shape[:2]; s = cloth(P, cols[0], th); q = np.tile(np.repeat(np.linspace(0, 1, m), n), 2) if t is None else np.tile(np.asarray(t, float).ravel(), 2); c = np.tile(np.tile(np.linspace(0, 1, n), m), 2); aurora(s, np.clip(q + .10 * np.sin(c * 17 + q * 5), 0, 1), cols, a); fold = np.sin(c * n * 1.57); dye(s, '#4a2fb0', ss(.2, 1, fold) * .16 * (1 - q)); s.n = None; return s
torn = lambda n, lo, hi, sd: (lambda z, k: np.where(np.arange(n) % 2 == 0, z, lo + (z - lo) * k))(rng(sd).uniform(lo + (hi - lo) * .45, hi, n), rng(sd + 1).uniform(.1, .6, n))
# ---- the skirt: an under-veil, and torn panels over it
def panel(a0, a1, n, m, rk, top, lo, hi, sd, cols=VEIL, wav=.10, waves=3, a=(.80, .28)):
    L = torn(n, lo, hi, sd); net = np.zeros((m, n, 3)); T = np.zeros((m, n)); ph = rng(sd + 2).uniform(0, TAU)
    for i in range(m):
        t = (i / (m - 1)) * L; z = top - t; u = np.linspace(0, 1, n); an = lerp(a0, a1, u) + .10 * np.sin(t * 5 + ph); R_ = (RAD(z) * rk + .010) * (1 + wav * t * np.sin(u * TAU * waves + ph)); net[i] = np.stack([np.sin(an) * R_, -np.cos(an) * R_, z + .02 * np.sin(u * 9 + ph)], 1); T[i] = t / hi
    return veil(net, cols, t=T, a=a)
s = panel(0, TAU, 25, 7, .86, 1.03, .62, 1.00, 3, ('#8a6cf5', '#5a4fe0', '#3f7df5', '#43d5f5', '#8dffd2'), .13, 6, (.85, .35)); parts.append((s, skw(s)))
for i in range(7): a = TAU * i / 7 + g.uniform(-.1, .1); s = panel(a, a + 1.12, 9, 7, 1.06 + .05 * (i % 2), 1.045, .55, 1.00, 10 + i * 3, VEIL if i % 3 else ('#ffe3f3', '#ff9ede', '#b06bff', '#5a7dff', '#5dffc0'), .10, 1.5); parts.append((s, skw(s)))
for i in range(9): a = TAU * i / 9 + .2; s = panel(a, a + .62, 5, 4, 1.32, 1.06, .20, .40, 60 + i * 3, ('#fff4fb', '#ffc9ea', '#c79bff'), .05, 1, (.9, .55)); parts.append((s, skw(s)))      # a little skirt of petals over it
# ---- the body: a dancer's bodice, laced with gold
rg = lambda z, w, d, y=0.0: [(math.cos(q) * w, y + math.sin(q) * d, z) for q in np.arange(16) / 16 * TAU]
bo = loft([rg(1.00, .100, .088), rg(1.08, .110, .092), rg(1.17, .083, .070), rg(1.25, .076, .064, -.004), rg(1.36, .102, .084, -.010), rg(1.45, .126, .096, -.012), rg(1.52, .134, .088, -.004), rg(1.58, .112, .066, .004), rg(1.625, .052, .046, .008), rg(1.70, .036, .036, .006), rg(1.80, .036, .038, .0)], '#b9a4ff'); bo.n = None; q = bo.p; grade(bo, [(1.0, '#8a6cf5'), (1.25, '#6f7dff'), (1.45, '#a58bff'), (1.53, '#e6d9ff'), (1.8, '#f6f0ff')], q[:, 2]); dye(bo, '#ff9ede', np.exp(-((np.abs(q[:, 0]) - .06) ** 2 / .0016 + (q[:, 2] - 1.43) ** 2 / .003)) * (q[:, 1] < 0) * .5); bo.a[:] = .75; parts.append((bo, r.weigh(bo, ['hips', 'waist', 'chest', 'neck'])))
BD = lambda x, z, o=.006: V(x, -(np.interp(z, [1.0, 1.08, 1.17, 1.25, 1.36, 1.45, 1.52], [.088, .092, .070, .068, .094, .108, .092]) + o) * math.sqrt(max(0, 1 - (x / np.interp(z, [1.0, 1.08, 1.17, 1.25, 1.36, 1.45, 1.52], [.100, .110, .083, .076, .102, .126, .134])) ** 2)), z)
for x in (1, -1): k = pipe([BD(.0, 1.06), BD(.030 * x, 1.16), BD(.012 * x, 1.24), BD(.050 * x, 1.33), BD(.085 * x, 1.42), BD(.066 * x, 1.49), BD(.034 * x, 1.46), BD(.050 * x, 1.42)], .0055, 5, 20, 'gold'); metal(k, 'gold'); parts.append((k, r.weigh(k, ['hips', 'waist', 'chest'])))
o = gem(.075, .028, 6, '#ff5aa0', a=.3); parts.append((at(o, BD(0, 1.50, .012), (160, 0, 0)), 'chest'))
for i in range(5): a = -.9 + i * .45; parts.append((metal(at(gem(.045, .014, 5, 'gold', a=1), DIR(a) * .112 + V(0, 0, 1.035), (180, 0, 0)), 'gold'), 'hips'))
# ---- a collar of ice slivers, standing like a fan behind her head
for i, a in enumerate(np.linspace(-78, 78, 9)): L = .40 - .10 * abs(a) / 78 + .05 * (i % 2); d = R(-26, 0, 0) @ V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); s = splinter(L, .034, ('#ff9ede', '#a07bff', '#48b6ff', '#8dffd2') if i % 2 else AUR, 4, (.72, .32), .22, 80 + i, flat=.4); parts.append((at(s, V(math.sin(math.radians(a)) * .135, .060, 1.575) + d * .06, aim(d, (0, -1, 0))), 'chest'))
# ---- arms, too long; hands of five long thoughts
for x, sd, sl in ((1, 'Left', 'sl'), (-1, 'Right', 'sr')):
    A, E, H_ = V(.13 * x, .0, 1.55), V(.60 * x, 0, 1.55), V(1.0 * x, 0, 1.55); s = pipe([A, lerp(A, E, .3), lerp(A, E, .7), E, lerp(E, H_, .3), lerp(E, H_, .8), H_], [.034, .033, .025, .024, .026, .017, .017], 8, 12, '#efe6ff'); s.a[:] = .8; dye(s, '#8a7bff', ss(.55, 1.0, np.abs(s.p[:, 0])) * .6); w = r.weigh(s, [sd + 'Arm', sd + 'ForeArm'], .03); parts.append((s, w))
    h = [ball(H_ + V(.045 * x, 0, -.002), (.052, .036, .018), '#cfc0ff', 9, 6)]
    for i, (y, L, up) in enumerate(((-.030, .25, .012), (-.011, .29, .004), (.009, .28, .000), (.027, .23, .008))): b0 = H_ + V(.078 * x, y, 0); h.append(horn([b0, b0 + V(L * .36 * x, y * .5, .020 + up), b0 + V(L * .70 * x, y * 1.0, .012), b0 + V(L * x, y * 1.5, -.040)], .0125, 5, '#cfc0ff', 7, .12))
    h.append(horn([H_ + V(.030 * x, -.026, 0), H_ + V(.075 * x, -.070, -.012), H_ + V(.150 * x, -.095, -.030)], .012, 5, '#cfc0ff', 5, .12)); h = fuse(h); u = np.clip((np.abs(h.p[:, 0]) - 1.02) / .34, 0, 1); grade(h, [(0, '#b9a4ff'), (.5, '#7fa8ff'), (1, '#8dffd2')], u); h.a[:] = lerp(.8, .22, u); parts.append((h, sd + 'Hand'))
    k = metal(at(turn([(.020, -.02), (.026, -.014), (.026, .014), (.020, .02)], 9, 'gold'), H_ - V(.035 * x, 0, 0), (0, 90, 0)), 'gold'); parts.append((k, sd + 'ForeArm'))
    # the sleeve: a torn wing that hangs from the forearm
    n, m = 9, 7; L = torn(n, .45, .96, 90 + x); net = np.zeros((m, n, 3)); T = np.zeros((m, n))
    for i in range(m): t = i / (m - 1) * L; u = np.linspace(0, 1, n); wd = lerp(1.0, .55, t / .96); net[i] = np.stack([x * (.80 + (u - .5) * .44 * wd), .022 * np.sin(u * 11 + t * 6), 1.548 - t], 1); T[i] = t / .96
    s = veil(net, VEIL if x > 0 else ('#ffe3f3', '#ff9ede', '#b06bff', '#5a7dff', '#5dffc0'), t=T); cw = chainw(r, [sl + '0', sl + '1', sl + '2'], s); k = ss(.05, .26, 1.548 - s.p[:, 2]); parts.append((s, cw * k + r.solid(s, sd + 'ForeArm') * (1 - k)))
    # a puff at the shoulder
    s = veil([[A + V(x * (.02 + .16 * q), 0, 0) + V(0, math.cos(c), math.sin(c)) * (.045 + .045 * math.sin(math.pi * min(1, q * 1.15)) + .012 * math.cos(c * 5)) for c in np.linspace(0, TAU, 13)] for q in np.linspace(0, 1, 6)], ('#fff4fb', '#ffc9ea', '#c79bff'), a=(.85, .6)); parts.append((s, sd + 'Arm'))
# ---- her head: a dark night behind the mask, two lights and a mouth that is there after all
hd = ball(HC + V(0, .035, .0), (.135, .135, .175), '#37219a', 16, 11); hd.a[:] = .9; parts.append((hd, 'head')); li = []
fa = ball(HC + V(0, -.030, -.01), (.118, .088, .158), '#7ff5e0', 14, 10); grade(fa, [(-.16, '#43d5f5'), (.0, '#c8fff0'), (.16, '#8a9bff')], fa.p[:, 2] - HC[2]); fa.a[:] = .10; parts.append((fa, 'light'))
mo = ball(HC + V(0, -.098, -.060), (.050, .030, .074), '#2a0f66', 12, 8); parts.append((mo, 'light'))
for x in (1, -1): parts.append((ball(HC + V(.052 * x, -.100, .042), (.030, .022, .040), '#2a0f66', 10, 7), 'light')); q = ball(HC + V(.052 * x, -.120, .042), (.011, .008, .013), '#fff6b8', 7, 5); q.a[:] = .03; parts.append((q, 'light'))
f = Field(HC - V(.20, .24, .25), HC + V(.20, .06, .24), .0068); f.ell(HC + V(0, -.03, .035), (.142, .138, .160)); f.limb(HC + V(0, -.055, -.04), HC + V(0, -.075, -.165), .098, .040, .05); f.limb(HC + V(0, -.160, .055), HC + V(0, -.186, -.022), .011, .021, .030); [f.limb(HC + V(.022 * x, -.158, .088), HC + V(.092 * x, -.128, .098), .012, .010, .022) for x in (1, -1)]; f.ell(HC + V(0, -.152, -.078), (.032, .020, .013), .012); f.ell(HC + V(0, -.146, -.098), (.024, .020, .011), .012)
f.ell(HC + V(0, -.012, .03), (.128, .126, .147), 0, cut=True); f.limb(HC + V(0, -.035, -.04), HC + V(0, -.050, -.16), .083, .024, .03, cut=True); [f.limb(HC + V(.030 * x, -.20, .040), HC + V(.076 * x, -.16, .056), .012, .015, .008, cut=True) for x in (1, -1)]; [f.ell(HC + V(.054 * x, -.17, .040), (.028, .06, .014), .008, cut=True) for x in (1, -1)]; f.halve(1, HC[1] - .045, -1); f.halve(0, .0012, 1); mk = blob(f, 700, '#fdf9ff'); q = mk.p - HC; ax_ = np.abs(q[:, 0]); inn = mk.normals() @ V(0, -1, 0) < -.15; dye(mk, '#a9c4ff', ss(-.02, -.17, q[:, 2]) * .35); dye(mk, '#cfe4ff', ss(.07, .16, q[:, 2]) * .5); dye(mk, '#ff6fae', np.exp(-(((ax_ - .080) / .030) ** 2 + ((q[:, 2] + .030) / .026) ** 2)) * (q[:, 1] < -.08)); dye(mk, '#e0246a', np.exp(-((ax_ / .026) ** 2 + ((q[:, 2] + .086) / .015) ** 2) ** 2) * (q[:, 1] < -.13) * 1.2); dye(mk, '#5a4fc4', np.exp(-(((ax_ - .058) / .042) ** 2 + ((q[:, 2] - .042 - .010 * (ax_ - .05) / .04) / .021) ** 2) ** 2) * (q[:, 1] < -.07) * .85); dye(mk, '#8a7bff', inn * .7); mk.a[:] = .9; dye(mk, '#ffc33d', ax_ < .0042)
parts += [(mk, 'maskL'), (mirror(mk), 'maskR')]      # two halves with a seam of gold: they open like a door
for x, b in ((1, 'maskL'), (-1, 'maskR')):
    [parts.append((horn([HC + V(.080 * x, -.146, .060), HC + V(.098 * x, -.150, .072 + .012 * i), HC + V((.112 + .006 * i) * x, -.146, .082 + .020 * i)], .0045, 4, '#4a2fb0', 3), b)) for i in range(3)]      # lashes
    k = metal(pipe([HC + V(q_ * x, y, z) for q_, y, z in ((.006, -.170, .110), (.040, -.158, .150), (.080, -.128, .128), (.112, -.092, .080), (.126, -.070, .020), (.112, -.075, -.050), (.090, -.090, -.075), (.098, -.095, -.050))], .0055, 5, 20, 'gold'), 'gold'); parts.append((k, b))
parts.append((at(gem(.040, .014, 5, '#48e0ff', a=.15), HC + V(.056, -.158, .004), (170, 0, 0)), 'maskL'))      # one tear, frozen
# ---- crown, and the long veil from it
for i, a in enumerate(np.linspace(-1.9, 1.9, 9)): L = (.10, .12, .15, .19, .27, .19, .15, .12, .10)[i]; o = V(math.sin(a) * .118, .02 - math.cos(a) * .118, 2.005); parts.append((at(splinter(L, .021, ('#ffe9a8', '#ff9ede', '#8ad8ff', '#8dffd2') if i % 2 else AUR, 4, (.7, .3), .15, 120 + i), o + V(0, 0, L * .15), R(0, 0, math.degrees(a)) @ R(12, 0, 0)), 'crown'))
k = metal(pipe([V(math.sin(a) * .122, .02 - math.cos(a) * .122, 2.0 + .012 * math.cos(a * 9)) for a in np.linspace(-2.1, 2.1, 30)], .0085, 5, 29, 'gold'), 'gold'); parts.append((k, 'crown'))
n, m = 13, 10; L = torn(n, .75, 1.16, 140); net = np.zeros((m, n, 3)); T = np.zeros((m, n))
for i in range(m):
    t = i / (m - 1) * L; u = np.linspace(-1, 1, n); sp = 1.75 - .75 * np.clip(t / .5, 0, 1); an = u * sp; wd = .150 + .16 * t; net[i] = np.stack([np.sin(an) * wd * (1 + .05 * np.sin(u * 14)), .03 + np.cos(an) * wd * lerp(1.0, .45, np.clip(t, 0, 1)) + .24 * t, 2.035 - t + .012 * np.cos(u * 14)], 1); T[i] = t / 1.16
s = veil(net, ('#fff4fb', '#e3b8ff', '#8a7bff', '#48b6ff', '#5dffc0'), t=T, a=(.72, .25)); cw = chainw(r, ['v%d' % i for i in range(4)], s); k = ss(1.93, 1.78, s.p[:, 2]) * ss(.02, .10, s.p[:, 1]); parts.append((s, cw * k + r.solid(s, 'head') * (1 - k)))
# ---- the red slippers at her belt
def slipper(): f = [ball((0, -.035, 0), (.028, .070, .022), '#ff3f5a', 9, 6), ball((0, -.095, -.004), (.021, .030, .016), '#ffb0b8', 8, 5), pipe([(0, .020, .012), (.020, .000, .016), (.016, -.050, .018), (0, -.066, .018), (-.016, -.050, .018), (-.020, .000, .016), (0, .020, .012)], .006, 4, 14, '#ff8a9a')]; return fuse(f)
P0 = V(.105, -.118, 1.045); parts += [(ribbon_, 'slip') for ribbon_ in (lock([P0, P0 + V(.045, -.055, -.06), P0 + V(.070, -.095, -.26)], [.020, .024, .022], [.006] * 3, (0, -1, 0), '#ff6f86', None, 6), lock([P0, P0 + V(.080, -.035, -.06), P0 + V(.135, -.070, -.34)], [.020, .024, .022], [.006] * 3, (0, -1, 0), '#ff6f86', None, 6))] + [(at(slipper(), P0 + V(.072, -.108, -.32), (74, 0, 12), 1.25), 'slip'), (at(slipper(), P0 + V(.138, -.085, -.405), (82, 0, -20), 1.25), 'slip')] + [(at(leaf(.075, .040, '#ff6f86', .3, .2, 3), P0 + V(.0, -.006, 0), (0, 40 + i * 70, 0)), 'slip') for i in range(-1, 2)]
r.marks['hand_r'] = ('RightHand', V(-1.12, 0, 1.54)); r.marks['mouth'] = ('light', HC + V(0, -.13, -.06)); r.one(parts, reach=.10, ground=None, ao=.55, low=.40)
# ================================================================ movements: everything she wears comes a little later than she does
HV = ['v%d' % i for i in range(4)]
def dress(p, u, wind=(0, 0), flare=0.0, n=1, amp=1.0, twirl=0.0, lift=0.0, vwind=None, vamp=1.0):
    """skirt and long veil: wind (back, side) in degrees at the hem, flare outward, twirl round her, a wave that runs down"""
    for i, a in enumerate(AN):
        M = []
        for j in range(3):
            w = (.35, .75, 1.0)[j]; q = amp * (4 + 4 * j) * S_(u * n, -.13 * j + i / SK * 2) + flare * (.5, .9, 1.1)[j] + lift * (1, .3, -.4)[j]; tan = V(math.cos(a), math.sin(a), 0); M.append(ry(wind[1] * w) @ rx(wind[0] * w) @ rz(twirl * w) @ about(tan, -q))
        turns(p, ['k%d%d' % (i, j) for j in range(3)], M)
    vw = wind if vwind is None else vwind; turns(p, HV, [ry(vw[1] * w + vamp * 5 * S_(u * n, -.12 * j)) @ rx(vw[0] * w + vamp * 5 * S_(u * n, -.12 * j + .2)) for j, w in enumerate((.35, .7, .95, 1.1))]); G = glob(p, 'hips'); p.R['slip'] = G.T @ rx(wind[0] * .5 + 9 * S_(u * n, .15)) @ ry(wind[1] * .5 + 8 * S_(u * n, .4))
def arms(p, u, L, R_, wind=(0, 0), n=1, amp=1.0):
    """each arm: (hand's place from the chest's joint, fingers, palm, elbow); then the sleeves hang, or stream"""
    c = place(p, 'chest')
    for s, a in (('Left', L), ('Right', R_)): reach(p, s, c + np.asarray(a[0], float), a[1], a[2], a[3])
    G, _ = p.solve()
    for x, s, q in ((1, 'Left', 'sl'), (-1, 'Right', 'sr')):
        F = G[s + 'ForeArm']; ax = F @ V(1, 0, 0); hz = unit(V(ax[0], ax[1], .0) + 1e-6) if math.hypot(ax[0], ax[1]) > .25 else unit(V(1, .3, 0)); g_ = F
        for j in range(3): w = (.5, .85, 1.1)[j]; M = ry(wind[1] * w + amp * 6 * S_(u * n, -.12 * j + .1 * x)) @ rx(wind[0] * w + amp * 6 * S_(u * n, -.12 * j)) @ frame2(hz, (0, 0, 1)) @ frame2((1, 0, 0), (0, 0, 1)).T; p.R['%s%d' % (q, j)] = g_.T @ M; g_ = M
def mask(p, k, tr=0.0): p.rot('maskL', 0, 84 * k + tr, -8 * k); p.rot('maskR', 0, -84 * k - tr, 8 * k); p.move('light', 0, -.045 * k, 0); p.move('crown', 0, .015 * k, .07 * k)
def mirror_(a): return tuple(np.asarray(q, float) * [-1, 1, 1] for q in a)
def mixa(A, B, k): return tuple(lerp(np.asarray(a, float), np.asarray(b, float), k) for a, b in zip(A, B))
HIGH = (V(.24, -.14, .92), V(-.62, -.10, .55), V(-.3, -.4, -.85), V(1, .2, .1)); LOW = (V(.52, -.34, -.42), V(-.55, -.60, -.45), V(-.5, .6, .4), V(1, .5, .2)); OUT_ = (V(1.00, -.12, .10), V(.92, -.20, .12), V(.1, -.25, -1), V(0, .4, -1)); BACK = (V(.44, .72, -.10), V(.30, .90, .20), V(.6, -.1, -.8), V(.8, -.4, -.5)); FACE = (V(.080, -.20, .44), V(-.30, -.10, .95), V(-.2, 1, .1), V(1, -.3, -.5)); CLAW = (V(.50, -.60, .62), V(.10, -.62, .78), V(-.1, -.8, -.6), V(1, .4, .1))
def body(p, x=0, y=0, z=0, lean=0, roll=0, yaw=0, arch=0, head=(0, 0, 0)): p.move('hips', x, y, z); p.rot('hips', lean * .5, yaw, roll * .4); p.rot('waist', lean * .3 + arch * .5, 0, roll * .5); p.rot('chest', lean * .2 + arch * .5, 0, roll * .5); p.rot('neck', -arch * .4 + head[0] * .3, head[1] * .3, head[2] * .35); p.rot('head', -arch * .3 + head[0] * .7, head[1] * .7, head[2] * .65)
def idle(u, p):
    """a slow port de bras, from one arm to the other; now and then the head tips over, too far"""
    k = .5 - .5 * math.cos(TAU * u); w = S_(u); tip = bump(u, .30, .40, .56) * 62 - bump(u, .80, .87, .97) * 38; body(p, .07 * w, 0, .035 * S_(u * 2), 2, 9 * w, 10 * w, 0, (4, -14 * w, tip)); dress(p, u, (0, -7 * S_(u, -.08)), 2 * S_(u * 2), 2, 1.0, 14 * S_(u, -.1)); arms(p, u, mixa(HIGH, LOW, k), mirror_(mixa(LOW, HIGH, k)), (0, -8 * S_(u, -.12)), 2); mask(p, .0 + .03 * bump(u, .36, .42, .50))
r.clip('idle', 6.4, idle)
def walk(u, p): w = S_(u); body(p, .06 * w, 0, .03 * S_(u * 2), 12, 7 * w, 12 * w, -4, (-8, -10 * w, 8 * w)); dress(p, u, (24, -6 * S_(u, -.1)), 0, 2, 1.2, 12 * S_(u, -.12)); k = .5 + .5 * w; arms(p, u, mixa(LOW, OUT_, k), mirror_(mixa(OUT_, LOW, k)), (26, 0), 2)
r.clip('walk', 2.2, walk); print('    walk: floats; made for 1.4 m/s')
def run(u, p): w = S_(u); body(p, .05 * w, 0, .04 * S_(u * 2) - .06, 44, 8 * w, 6 * w, -14, (-26, 0, 10 * w)); dress(p, u, (62, 0), -4, 2, 1.5, 0, 0, (74, 0), 1.6); L = mixa(BACK, (V(.56, .60, .12), V(.42, .86, .24), V(.6, -.1, -.8), V(.8, -.4, -.5)), .5 + .5 * w); arms(p, u, L, mirror_(mixa(L, BACK, .5)), (70, 0), 2, 1.4)
r.clip('run', 1.1, run); print('    run: floats; made for 5.0 m/s')
def rake(u, p):
    """one long hand goes up and back, and rakes down across"""
    g_ = key(u, (0, 0), (.28, 1), (.37, 1.05), (.47, 0), (1, 0)); s = key(u, (0, 0), (.36, 0), (LAND, 1), (.60, 1.08), (1, 0)); body(p, 0, .10 * g_ - .28 * s, .05 * g_ - .10 * s, -10 * g_ + 26 * s, 8 * g_ - 8 * s, -34 * g_ + 38 * s, 0, (6 * g_ - 8 * s, 26 * g_ - 26 * s, -20 * g_ + 14 * s)); dress(p, u, (-10 * g_ + 26 * s, 0), 0, 1, 1.0, -26 * g_ + 34 * s); UP = (V(-.42, .22, .94), V(-.05, .25, .96), V(.1, -1, .2), V(-1, .3, .0)); MID = (V(-.30, -.98, .10), V(.05, -.95, -.28), V(.3, .1, -.95), V(-1, .2, .2)); DN = (V(.34, -.80, -.42), V(.55, -.55, -.62), V(.2, .6, -.7), V(-1, .1, .2)); a = mirror_(LOW); a = mixa(a, UP, float(ss(0, .30, u))) if u < .36 else mixa(UP, MID, float(ss(.36, LAND, u))) if u < LAND else mixa(MID, DN, float(ss(LAND, .56, u))) if u < .66 else mixa(DN, mirror_(LOW), float(ss(.66, 1, u))); arms(p, u, mixa(HIGH, (V(.62, .40, .10), V(.7, .6, .2), V(.2, 0, -1), V(1, .1, -.4)), s), a, (20 * s, 0), 1)
r.clip('attack', 1.2, rake, False)
def whirl(u, p):
    """a pirouette: the veils fly out and cut"""
    q = 360 * float(ss(.16, .66, u)); s = bump(u, .22, LAND, .86); d = bump(u, 0, .16, .34); p.R['root'] = rz(q); body(p, 0, 0, .10 * s - .10 * d, 4 * d, 0, -24 * d, -6 * s, (-4, 24 * d, 0)); dress(p, u, (0, 0), 42 * s, 2, 1.0, -46 * s + 14 * d, 0, (22 * s, 0)); G_ = (V(.30, -.42, .10), V(-.70, -.65, .0), V(-.4, .8, .2), V(1, .3, .1)); h_ = key(u, (0, 0), (.16, 1), (.66, 1), (1, 0)); L = mixa(mixa(HIGH, G_, h_), OUT_, s); R_ = mixa(mixa(LOW, G_, h_), OUT_, s); arms(p, u, L, mirror_(R_), (0, 0), 2)
r.clip('attack2', 1.4, whirl, False)
def casting(p, u, k=1.0): body(p, 0, .02, .10 + .03 * S_(u), -6, 3 * S_(u), 0, -10, (-14, 0, 10 * S_(u))); dress(p, u, (0, 0), 12, 1, 1.6, 20, 0, (14, 0), 1.6); c = V(.05 * S_(u), .05 * S_(u, .25), 0); H2 = (V(.50, -.40, .78) + c, V(.12, -.40, .90), V(-.5, -.6, .3), V(1, .3, -.2)); H3 = (V(.50, -.40, .78) - c, *H2[1:]); arms(p, u, H2, mirror_(H3), (0, 0), 1, 1.4); mask(p, .05 + .03 * S_(u * 4))
r.clip('cast', 1.6, lambda u, p: casting(p, u))
def go(u, p): s = key(u, (0, 0), (.32, 1), (1, 0)); body(p, 0, -.18 * s, .10 * (1 - u), -6 + 24 * s, 0, 0, -8, (-10, 0, 0)); dress(p, u, (22 * s, 0), 12 * (1 - s), 1, 1.0, 20 * (1 - s)); A = (V(.50, -.40, .78), V(.12, -.40, .90), V(-.5, -.6, .3), V(1, .3, -.2)); a = mixa(A, (V(.26, -1.02, .16), V(-.05, -.98, .05), V(0, -.2, -1), V(1, .2, -.2)), s); arms(p, u, a, mirror_(a), (18 * s, 0)); mask(p, .3 * s)
r.clip('cast_go', .5, go, False)
def wail(u, p):
    """hides her face in her hands, folds up small; and at the blow the arms fly open, and the mask"""
    c = key(u, (0, 0), (.24, 1), (.39, 1.05), (LAND, 0), (1, 0)); s = key(u, (0, 0), (.40, 0), (LAND, 1), (.76, 1), (.94, 0), (1, 0)); sh = S_(u * 22) * (c * .35 + s); body(p, .010 * sh, .06 * c - .26 * s, -.16 * c + .16 * s, 20 * c + 8 * s, 1.0 * sh, 0, 16 * c - 14 * s, (22 * c - 22 * s, 0, 3 * sh)); dress(p, u, (10 * s, 0), -6 * c + 34 * s + 3 * sh, 3, 1 + s, 26 * s, 0, (46 * s, 0), 1 + 2 * s); o = (V(.88, -.42, .46), V(.75, -.45, .50), V(0, -.9, .1), V(.6, .5, -.6)); a, b = mixa(HIGH, FACE, min(c, 1)), mixa(LOW, FACE, min(c, 1)); arms(p, u, mixa(a, o, s), mirror_(mixa(b, o, s)), (18 * s, 0), 3, 1 + 1.5 * s); mask(p, s, 4 * sh * s)
r.clip('wail', 2.2, wail, False)
def hit(u, p): q = key(u, (0, 0), (.20, 1), (.5, .5), (1, 0)); body(p, 0, .16 * q, .02 * q, -22 * q, 6 * q, 16 * q, 0, (18 * q, 0, -30 * q)); dress(p, u, (-24 * q, 0), 6 * q, 1, 1.0, 10 * q); fl = (V(.62, -.62, .30), V(.5, -.8, .3), V(0, -.7, -.6), V(1, .3, .3)); arms(p, u, mixa(HIGH, fl, q), mirror_(mixa(LOW, fl, q)), (-26 * q, 0)); mask(p, .16 * q)
r.clip('hit', .5, hit, False)
def death(u, p):
    """her last curtsey: she sinks into her own veils, the head goes down, and they settle round her like snow"""
    a = float(ss(.02, .30, u)); s = float(ss(.26, .74, u)); e = float(ss(.55, .92, u)); body(p, 0, .10 * s, .06 * bump(u, 0, .12, .30) - .90 * s, 10 * a + 44 * s, 0, 0, 8 * s, (12 * a + 26 * s, 0, 22 * e)); z = .14
    for i, an in enumerate(AN):      # the veils lie out flat round her
        M = []
        for j in range(3): f = float(ss(.24 + .05 * j, .66 + .05 * j, u)); th = 8 * a + f * (56, 84, 91)[j]; M.append(rz(20 * f) @ about(V(math.cos(an), math.sin(an), 0), -th))
        turns(p, ['k%d%d' % (i, j) for j in range(3)], M)
    turns(p, HV, [rx(lerp(6 * S_(u * 2, -.1 * j), (58, 72, 88, 92)[j], s)) for j in range(4)]); p.R['slip'] = glob(p, 'hips').T @ rx(-70 * s) @ rz(40 * s); mask(p, .10 * bump(u, .0, .1, .3)); w0 = (V(.92, -.10, -.20), V(.85, -.25, -.35), V(.1, -.1, -1), V(.2, .5, .6)); c = place(p, 'chest'); FL = (V(.82, -.52, .05) * [1, 1, 0] + V(0, 0, .05 - c[2]), V(.72, -.66, -.06), V(0, 0, -1), V(.5, .2, 1)); arms(p, u, mixa(mixa(HIGH, w0, a), FL, s), mirror_(mixa(mixa(LOW, w0, a), FL, s)), (0, 0), 1, 1 - s)
    if s > 0:      # the sleeves lie on the ground, away from her
        G, _ = p.solve()
        for x, n_, q in ((1, 'Left', 'sl'), (-1, 'Right', 'sr')):
            g_ = G[n_ + 'ForeArm']; hz = unit(V(x * .8, -.6, 0)) * x
            for j in range(3): M0 = frame2(hz, (0, 0, 1)) @ frame2((1, 0, 0), (0, 0, 1)).T; M1 = frame2(hz, V(.6 * x * -1 * -1, .8, .06 + .02 * j) * -1) @ frame2((1, 0, 0), (0, 0, 1)).T; M = orth(M0 * (1 - s) + M1 * s); p.R['%s%d' % (q, j)] = g_.T @ M; g_ = M
r.clip('death', 2.2, death, False)
lands(r, 'attack', 'attack2', 'wail'); q = r.posed('idle', 0); print('    in idle: from %.2f to %.2f m high' % (q[:, 2].min(), q[:, 2].max())); q = r.posed('death', len(r.clips['death'][0]) - 1); print('    dead: from %.2f to %.2f' % (q[:, 2].min(), q[:, 2].max())); r.save(OUT)
