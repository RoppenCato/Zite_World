"""mawgrim: the hydra of the drowned shrine. It has no hind legs: two huge webbed arms haul the barrel of its breast along, the finned tail swims behind on the ground.
Three heads, three tempers, three breaths: a (middle) FIRE, a proud and cross king; b (its left) FROST, a lady with her nose in the air; c (its right) VENOM, a merry toad with its tongue out.
On its back an egg. At half its life the egg cracks: d, the fourth, newly born, the shell still on its head.
Every clip is there twice: `idle` with three heads, `idle_4` with four (the clip `fourth` leads from the one to the other)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
OUT = args()[0]; g = rng(4); I3 = np.eye(3)
r = Rig({'root': (None, (0, 0, 0)), 'chest': ('root', (0, -.20, 1.75), (0, .70, 1.50), 1.1)})
TJ = [V(0, .70, 1.50), V(0, 1.50, .98), V(0, 2.40, .64), V(0, 3.20, .50), V(0, 3.95, .40), V(0, 4.65, .30), V(0, 5.30, .22), V(0, 5.90, .16)]; TAIL = ['belly'] + ['tail%d' % i for i in range(1, 7)]
for i, b in enumerate(TAIL): r.bone(b, 'chest' if i == 0 else TAIL[i - 1], TJ[i], TJ[i + 1], .5)
for x, s in ((1, 'L'), (-1, 'R')): r.bone('u' + s, 'chest', (1.0 * x, -.60, 1.70), (1.80 * x, -.25, 1.38), .4); r.bone('l' + s, 'u' + s, (1.80 * x, -.25, 1.38), (1.68 * x, -1.10, .20), .3); r.bone('h' + s, 'l' + s, (1.68 * x, -1.10, .20), (1.72 * x, -1.60, .12), .25); r.bone('fl' + s, 'belly', (.70 * x, 1.45, .75), (1.7 * x, 1.95, .25), .2)
NB = {'a': (V(0, -.80, 2.35), unit(V(0, -.25, 1)), 3.35), 'b': (V(.66, -.66, 2.12), unit(V(.55, -.25, 1)), 3.05), 'c': (V(-.66, -.66, 2.12), unit(V(-.55, -.25, 1)), 2.95), 'd': (V(0, .42, 2.62), unit(V(0, .05, 1)), 3.60)}; NK = {n: [n + str(i) for i in range(1, 7)] for n in NB}
for n, (b, d, L) in NB.items():
    for i in range(6): r.bone(n + str(i + 1), 'chest' if i == 0 else n + str(i), b + d * L * i / 6, b + d * L * (i + 1) / 6, .3)
    r.bone(n + 'h', n + '6', b + d * L, b + d * L + V(0, -.9, .1), .3); r.bone(n + 'j', n + 'h', b + d * L + V(0, -.12, -.03), b + d * L + V(0, -.9, -.1), .1)
EC = V(0, .42, 3.08); r.bone('egg', 'chest', EC - V(0, 0, .5), EC, .4); r.bone('cap', 'egg', EC + V(0, 0, .12), EC + V(0, 0, .6), .3); DH = r.head['dh']; r.bone('dlid', 'dh', DH + V(0, -.2, .2), DH + V(0, -.3, .2), .1); BL = NB['a'][0] + NB['a'][1] * .42 + V(0, -.60, -.06); r.bone('bell', 'a1', BL, BL - V(0, 0, .3), .1); r.bone('tong', 'cj', r.head['cj'] + V(0, -.62, .06), r.head['cj'] + V(.1, -.8, -.3), .1)
SEA, DEEP, BEL = '#1fa0a8', '#23489a', '#ffd98a'; parts = []
# the body: a barrel on arms, running out into the tail
f = Field(V(-1.75, -1.65, .02), V(1.75, 6.15, 3.05), .055); f.ell(V(0, -.15, 1.72), (1.18, 1.22, .98)); f.ell(V(0, .95, 1.34), (1.02, 1.15, .86), .25); f.chain([V(0, 1.3, 1.05), *TJ[2:]], [.80, .60, .47, .37, .27, .185, .10], .25); [f.ell(V(.86 * x, -.48, 1.78), (.52, .60, .56), .22) for x in (1, -1)]; [f.ell(NB[n][0] - NB[n][1] * .1, (.60, .58, .42), .24) for n in 'abc']
bod = blob(f, 4200, SEA, 1); q, N = bod.p, bod.normals(); dye(bod, DEEP, ss(.15, .95, N[:, 2]) * .85); spots(bod, '#3fd0b0', 3, 1.5, .34, .08, ss(-.5, .2, N[:, 2]) * .75); un = ss(-.05, -.55, N[:, 2]); fr = ss(-.35, -.75, N[:, 1]) * ss(.95, .55, np.abs(q[:, 0])) * (q[:, 1] < 0); pl = np.clip(un + fr, 0, 1); dye(bod, BEL, pl * .95); dye(bod, '#e8884a', pl * (np.sin(np.where(q[:, 1] < -.5, q[:, 2] * 17, q[:, 1] * 12)) > .72) * .55); parts.append((bod, r.smooth(bod, chainw(r, ['chest'] + TAIL, bod), 3)))
# fins along the back of the tail, a fan at its end, moss and lilies on the shoulders
for i in range(11): t = i / 10; y = 1.45 + 3.9 * t; z = float(np.interp(y, [1.3, 2.4, 3.2, 3.95, 4.65, 5.3], [1.86, 1.20, .93, .74, .55, .38])) - .05; h = (.62 - .30 * t) * (1 if i % 2 == 0 else .72); s = lock([V(0, y, z - .06), V(0, y + .10, z + h * .5), V(0, y + .34, z + h)], [.40 * (1 - .4 * t), .30 * (1 - .4 * t), .03], [.10, .06, .02], (1, 0, 0), 'coral', 'yellow', 4, .2, 6); parts.append((s, chainw(r, ['chest'] + TAIL, s)))
for a, k in ((-38, .85), (0, 1.1), (38, .85)): s = at(leaf(1.15 * k, .62 * k, 'coral', .06, .15, 6, 'yellow', .55, 0, .03), TJ[-1] - V(0, .16, 0), R(0, 0, 180) @ R(a, 0, 0) @ R(0, 90, 0)); parts.append((s, 'tail6'))
for x, s in ((1, 'L'), (-1, 'R')):
    B = r.head['fl' + s]
    for a, k in ((20, .8), (52, 1.0), (84, .75)): w = at(leaf(1.15 * k, .52 * k, 'coral', .22, .15, 5, 'yellow', .55, 0, .04), B - V(.12 * x, 0, 0), R(0, 0, x * (180 - a)) @ R(18, 0, 0)); parts.append((w, 'fl' + s))
MS = [(V(1.02, -.32, 2.30), .30), (V(-1.0, -.10, 2.28), .34), (V(.62, .62, 2.25), .26), (V(-.60, .80, 2.18), .30), (V(.1, 1.35, 1.95), .28)]
for i, (c, k) in enumerate(MS): n_ = unit(c - V(0, .2, 1.4)); parts.append((at(ball((0, 0, 0), (k, k, k * .30), 'moss', 10, 6, .2, i), c - n_ * .05, aim(n_)), 'chest')); parts += [(weed(c + V(math.cos(a) * k * .8, math.sin(a) * k * .8, 0) - n_ * .02, .42, .15, 'moss', 'lime', 0, i * 4 + j, unit(V(math.cos(a), math.sin(a), -1.0)), n_, 3), 'chest') for j, a in enumerate(np.linspace(.4, 5.8, 4))]
for i, (c, a) in enumerate(((V(1.12, -.18, 2.36), 20), (V(-.98, .12, 2.38), 160))): n_ = unit(c - V(0, .2, 1.4)); L_ = leaf(.52, .50, 'leaf2', .04, -.1, 5, 'lime', .5, 0, .02); parts.append((at(L_, c + n_ * .06, aim(n_) @ R(0, 0, a)), 'chest')); parts.append((at(petals(9, .24, .13, 'pink', 42, 'yellow', 'white', .3, 2, .2, i, 1.0, 0), c + n_ * .10, aim(n_)), 'chest'))
# the arms
def hand_(x):
    o = V(1.68 * x, -1.10, .0); f = Field(o + V(-.80, -1.05, 0), o + V(.80, .45, .62), .032); f.ell(o + V(0, -.12, .19), (.33, .36, .19)); f.limb(o + V(0, .02, .22), o + V(0, .02, .42), .24, .26, .10); T = []
    for j, a in enumerate((-46, -15, 16, 48)): d = V(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0); l = (.60, .74, .74, .58)[j]; f.chain([o + d * .22 + V(0, 0, .18), o + d * l * .62 + V(0, 0, .20), o + d * l + V(0, 0, .11)], [.15, .125, .105], .06); T.append((d, l))
    for j in range(3): d = unit(T[j][0] + T[j + 1][0]); f.ell(o + d * .40 + V(0, 0, .09), (.17, .22, .055), .05)
    f.halve(2, .005, 1); s = blob(f, 760, SEA); q = s.p - o; dye(s, 'coral', ss(.13, .06, q[:, 2]) * ss(.30, .45, np.hypot(q[:, 0], q[:, 1])) * .9); dye(s, DEEP, ss(.2, .9, s.normals()[:, 2]) * ss(.6, .1, np.hypot(q[:, 0], q[:, 1])) * .7); out = [s] + [horn([o + d * (l - .02) + V(0, 0, .13), o + d * (l + .16) + V(0, 0, .14), o + d * (l + .32) + V(0, 0, .02)], .075, 7, '#fff0c0', 5) for d, l in T]; return fuse(out)
for x, s in ((1, 'L'), (-1, 'R')):
    A, B, C_ = r.head['u' + s], r.head['l' + s], r.head['h' + s]; arm = tube([A - V(.35 * x, 0, .05), A + V(.10 * x, 0, .04), lerp(A, B, .6) + V(0, 0, .06), B, lerp(B, C_, .35) + V(.04 * x, 0, 0), lerp(B, C_, .75), C_ + V(0, 0, .02)], [.46, .54, .45, .375, .37, .29, .25], 14, 26, SEA, lambda t, a: .03 * np.sin(a * 2 + t * 7)); n_ = arm.normals(); dye(arm, DEEP, ss(.1, .9, n_[:, 2] * .7 + n_[:, 0] * x * .5) * .8); dye(arm, BEL, ss(-.2, -.7, n_[:, 0] * x) * .7); spots(arm, '#3fd0b0', 6, 2.2, .3, .08, .7); parts.append((arm, r.smooth(arm, r.weigh(arm.p, ['chest', 'u' + s, 'l' + s, 'h' + s], .06), 3))); parts.append((hand_(x), 'h' + s))
    for j in range(4): t = (.0, .28, .52, .76)[j]; o = lerp(B, C_, t); d = unit(V(.75 * x, .85, .25)); h = .62 - .13 * j; k = lock([o + d * .20, o + d * (.30 + h * .5), o + d * (.28 + h) + V(0, 0, .18)], [.34 - .05 * j, .26 - .04 * j, .02], [.10, .06, .02], unit(np.cross(d, V(0, 0, 1))), 'coral', 'yellow', 4, .2, 6); parts.append((k, 'l' + s))
# ---------------------------------------------------------------- necks
def fr_(n): return frame2(NB[n][1], (1, 0, 0)) @ frame2((0, 0, 1), (1, 0, 0)).T
def neck_(n, rr, col, bel=BEL, seg=26, sides=14):
    b, d, L = NB[n]; M = fr_(n); T = np.linspace(-.12, 1.0, 7); s = tube([V(0, 0, L * t) for t in T], list(np.interp(T, [-.12, 0, .25, .55, .85, 1.0], rr)), sides, seg, SEA, lambda t, a: .018 * math.sin(t * 60)); q, N_ = s.p.copy(), s.normals(); t = q[:, 2] / L; dye(s, col, ss(.22, .72, t)); dye(s, DEEP, ss(.2, .9, N_[:, 1]) * ss(.75, .2, t) * .8); spots(s, mix(col, 'white', .35), ord(n), 3.0, .28, .08, ss(-.4, .2, N_[:, 1]) * .6); m_ = ss(-.45, -.72, N_[:, 1]) * (ss(.05, .22, t) if n in 'bc' else 1); dye(s, bel, m_ * .95); dye(s, mix(bel, '#d0603a', .55), m_ * (np.sin(q[:, 2] * 24) > .74) * .6); s.p = b + q @ M.T; s.n = None; k_ = ss(-.01, .15, t); W_ = chainw(r, NK[n], s) * k_; W_[r.ix('chest')] += 1 - k_; parts.append((s, W_)); return M
def onneck(n, t, y=0.0, x=0.0): b, d, L = NB[n]; return b + fr_(n) @ V(x, y, L * t)
def addn(n, s): parts.append((s, chainw(r, NK[n], s)))
neck_('a', [.42, .54, .45, .37, .32, .27], '#ff5a3c'); neck_('b', [.40, .49, .38, .29, .24, .20], '#9fe0ff', '#f4fbff'); neck_('c', [.42, .51, .43, .37, .34, .30], '#a6d92e', '#fff2a0'); neck_('d', [.29, .28, .24, .21, .19, .17], '#ff9ccc', '#fff0d0', 22, 11)
Ra = lambda t, v: float(np.interp(t, [0, .25, .55, .85, 1.0], v))
for i in range(12): t = .10 + .80 * i / 11; o = onneck('a', t, Ra(t, [.56, .45, .37, .32, .27]) - .05); u = fr_('a') @ V(0, .55, 1); h = (.34, .54)[i % 2] * (1.1 - .3 * t); addn('a', lock([o, o + fr_('a') @ V(0, h * .55, h * .35), o + fr_('a') @ V(0, h * .75, h * 1.05)], [.30, .24, .02], [.12, .08, .02], (1, 0, 0), '#ff8a1f', '#ffe84a', 4, .25, 6))
for i in range(9): t = .14 + .74 * i / 8; w = .30 - .12 * t; o = onneck('b', t, Ra(t, [.50, .38, .29, .24, .20]) - .06); s = gem((.40, .26)[i % 2] * 1.1, .085, 5, '#8fdcff', .5, .8, (0, 0), i, .5, .36); addn('b', at(s, o, aim(fr_('b') @ V(0, 1, .75))))
for i in range(7): t = .12 + .74 * i / 6; o = onneck('c', t, Ra(t, [.52, .43, .37, .34, .30]) - .03); h = .30 - .05 * (i % 2); addn('c', at(leaf(h * 1.7, .40, 'violet', .10, .2, 4, 'pink', .55, 0, .04), o, frame2(fr_('c') @ V(0, 1, .55), fr_('c') @ V(1, 0, 0)) @ frame2((0, -1, 0), (0, 0, 1)).T))
for i in range(14): t = g.uniform(.12, .92); a = g.uniform(-1.0, 1.0) * 1.7; R_ = Ra(t, [.52, .43, .37, .34, .30]) * .96; o = onneck('c', t, math.cos(a) * R_, math.sin(a) * R_); addn('c', ball(o, g.uniform(.04, .085), 'violet', 6, 4))
for i in range(5): t = .2 + .15 * i; addn('d', ball(onneck('d', t, Ra(t, [.28, .24, .21, .19, .17])), (.06, .08, .08), 'coral', 6, 4))
# the shrine's ring round the middle neck, its bell still on it
M = fr_('a'); ring = turn([(.50, -.10), (.60, -.12), (.66, -.05), (.66, .05), (.60, .12), (.50, .10)], 22, 'gold'); ring = crisp(ring, 40); metal(ring, 'gold'); dye(ring, 'verdigris', ss(.5, .72, noise(ring.p[:, 0] * 5, ring.p[:, 1] * 5, 2)) * .85); parts.append((at(ring, onneck('a', .125), M), 'a1'))
for i in range(8): a = i * 45 + 22; parts.append((at(at(rune(i + 1, .13, .16, 'cyan', .10, .02), (0, -.665, -.065)), onneck('a', .125), M @ R(0, 0, a)), 'a1'))
bell = metal(crisp(turn([(.0, -.34), (.17, -.34), (.185, -.30), (.13, -.20), (.105, -.08), (.05, -.02), (.0, -.01)], 14, 'gold'), 40), 'gold'); dye(bell, 'verdigris', ss(.55, .7, noise(bell.p[:, 0] * 7, bell.p[:, 2] * 7, 3)) * .8); parts.append((at(fuse([bell, metal(ball((0, 0, -.36), .055, 'copper', 7, 5), 'copper')]), BL, (0, 0, 0), 1.15), 'bell'))
# ---------------------------------------------------------------- heads
def head_(n, k, w, L, nose, col, tip, chin, br, eyes, teeth, brow=.0, high=1.0, tris=(1500, 700)):
    """k: how long in metres; w how broad, L how long the muzzle, nose its end's radius"""
    H = r.head[n + 'h']; w7 = w ** .7; put = lambda s, b='h': parts.append((at(s, H, (0, 0, 0), k), n + b)); ye = -.95 * L; hw = lambda y: float(np.interp(-y, [.20, .28, (.28 - ye) / 2, -ye], [.22 * w, .21 * w, .165 * w7, nose * .98]))
    f = Field(V(-.48 * max(w, 1), ye - .22, -.02), V(.48 * max(w, 1), .20, .62), .021); f.ell(V(0, -.18, .16 * high), (.25 * w, .27, .22 * high)); f.chain([V(0, -.28, .13), V(0, (-.28 + ye) / 2, .09), V(0, ye, .085)], [.21 * w, .165 * w7, nose], .06); [f.ell(V(.17 * w * x, -.20, .08), (.11, .16, .12), .05) for x in (1, -1)]; [f.ell(V(nose * .55 * x, ye - .01, .085 + nose * .75), (.042, .055, .034), .02) for x in (1, -1)]
    for (ex, ey, ez), er, *_ in eyes: f.ell(V(ex * .96, ey + .015, ez + er * .55 + brow * .02), (er * 1.15, er * 1.35, er * .95), .035)
    if brow: [f.limb(V(.05 * x, -.46, .24 * high), V(.23 * x * w, -.24, .335 * high), .040 * brow, .052 * brow, .03) for x in (1, -1)]
    for (ex, ey, ez), er, lk, *_ in eyes: f.ell(V(ex, ey, ez) + unit(V(*lk)) * er * .55, (er * .98,) * 3, .01, cut=True)
    f.halve(2, .018, 1); s = blob(f, tris[0], col, 1); q, N_ = s.p, s.normals(); dye(s, tip, ss(-.45, ye, q[:, 1]) * .85); dye(s, mix(col, DEEP, .45), ss(.3, 1, N_[:, 2]) * ss(-.35, .1, q[:, 1]) * .7); dye(s, '#7a2050', ss(-.55, -.8, N_[:, 2]) * (q[:, 2] < .05)); [dye(s, '#5a1f4a', np.exp(-((q - V(nose * .55 * x, ye - .045, .09 + nose * .78)) ** 2).sum(1) / .0007)) for x in (1, -1)]; put(s)
    f = Field(V(-.44 * max(w, 1), ye - .16, -.36), V(.44 * max(w, 1), .16, .06), .021); f.chain([V(0, -.08, -.06), V(0, ye * .5, -.085), V(0, ye * .95, -.06)], [.19 * w, .150 * w7, nose * .86], .05); f.halve(2, -.002, -1); f.ell(V(0, ye * .55, .03), (.115 * w7, -ye * .40, .065), .01, cut=True); s = blob(f, tris[1], chin, 1); q, N_ = s.p, s.normals(); dye(s, col, ss(.10, .16, np.abs(q[:, 0]) / w) * .7); dye(s, '#7a2050', ss(.45, .75, N_[:, 2])); put(s, 'j'); put(glow(ball((0, -.17, .0), (.13 * w, .11, .075), br, 9, 6), br, .10)); tg = lock([V(0, -.14, -.02), V(0, ye * .5, .0), V(0, ye * .80, .015), V(0, ye * .92, .03)], [.12 * w7, .13 * w7, .10 * w7, .03], [.03] * 4, (0, 0, 1), 'rose', 'pink', 6, .25, 6); put(tg, 'j')
    for y, l, up in teeth:
        for x in (1, -1): X = hw(y * L) * (.90 if y > -.93 else .55) * x; put(horn([V(X, y * L, .035 if not up else -.03), V(X * 1.05, y * L - .01, (-.045 if not up else .045) * l), V(X * 1.0, y * L + .0, (-.125 if not up else .125) * l)], .030 * min(l, 1.3) ** .5, 6, '#fff6d8', 3), 'j' if up else 'h')
    for (ex, ey, ez), er, lk, ir, sl, ld, lc in eyes: put(eye((ex, ey, ez), er, lk, ir, '#fff6d8', .50, sl, .45, lc, ld))
    return put
T3 = [(-.40, .8, 0), (-.55, 1.1, 0), (-.70, .8, 0), (-.84, 1.5, 0), (-.96, .9, 0), (-.48, .8, 1), (-.63, .9, 1), (-.78, .9, 1), (-.91, 1.4, 1)]
# a: fire, the king
P = head_('a', 1.30, 1.05, 1.0, .105, '#f04a32', '#ffb03a', '#ffcf7a', '#ff8a1a', [((.185 * x, -.37, .215), .070, (.75 * x, -1, .12), '#ffe020', .30, .38, '#b02a3a') for x in (1, -1)], T3, 1.25)
for x in (1, -1):
    P(horn([V(.13 * x, -.12, .30), V(.24 * x, .10, .44), V(.30 * x, .36, .50), V(.27 * x, .58, .66)], .085, 9, '#ffe2a0', 12, .03, 5)); P(horn([V(.25 * x, -.10, .10), V(.38 * x, .05, .08), V(.42 * x, .22, .14)], .050, 7, '#ffe2a0', 7, .03, 3))
    for j, a in enumerate((8, 38, 66)): d = V(.62 * x, math.cos(math.radians(a)), math.sin(math.radians(a)) * .9 - .25); P(lock([V(.20 * x, -.06, .14), V(.20 * x, -.06, .14) + d * .18, V(.20 * x, -.06, .14) + d * (.40 - .05 * j) + V(0, 0, .04)], [.13, .11, .01], [.05, .035, .01], (x, 0, .5), '#ff8a1f', '#ffe84a', 4, .2, 6))
for j in range(3): P(horn([V(0, -.62 + .16 * j, -.16), V(0, -.58 + .16 * j, -.26 - .03 * j), V(0, -.48 + .16 * j, -.36 - .04 * j)], .045, 6, '#ff8a1f', 5), 'j')
P(lock([V(0, -.46, .27), V(0, -.22, .47), V(0, .04, .62)], [.12, .16, .02], [.07, .06, .02], (1, 0, 0), '#ff8a1f', '#ffe84a', 5, .2, 6))
# b: frost, the lady
P = head_('b', 1.16, .82, 1.12, .062, '#8fd6ff', 'white', '#f0faff', '#7fe8ff', [((.150 * x, -.34, .205), .062, (.85 * x, -1, -.08), '#8a4cf0', .42, .58, '#7a6fe0') for x in (1, -1)], [(-.45, .7, 0), (-.60, .8, 0), (-.76, .7, 0), (-.93, 1.5, 0), (-.70, .6, 1), (-.86, .8, 1)], .5, .95)
for i, (a, h) in enumerate(((0, .50), (28, .38), (-28, .38), (56, .27), (-56, .27))): P(at(gem(h, .055, 6, '#9fe8ff', .5, .8, (0, 0), i, .5, .30), V(.20 * math.sin(math.radians(a)), -.10 + .05 * abs(a) / 56, .33 - .08 * abs(a) / 56), aim(V(math.sin(math.radians(a)) * .8, .45, 1))))
for x in (1, -1):
    for j, a in enumerate((62, 30, -2, -32)): d = unit(V(.8 * x, .55, math.sin(math.radians(a)) * 1.2)); P(at(leaf((.46, .50, .44, .32)[j], .15, '#d8f0ff', .05, .3, 4, '#b48cff', .55, 0, .015), V(.17 * x, -.05, .12), frame2(d, V(-.4 * x, -1, .2)) @ frame2((0, -1, 0), (0, 0, 1)).T))
    for j in range(3): P(at(leaf(.11, .028, '#5a3fb0', -.3, .1, 3, None, .4, 0, .006), V(.165 * x + .02 * x * j, -.385 + .035 * j, .235), R(0, 0, x * (28 + 22 * j)) @ R(-32, 0, 0)))
for j in range(4): P(horn([V(0, -.86 + .17 * j, -.11 - .02 * j), V(0, -.85 + .17 * j, -.24 - .03 * j), V(0, -.84 + .17 * j, -.34 - .05 * j)], .034, 5, '#c8f2ff', 4), 'j')
# c: venom, the toad
P = head_('c', 1.14, 1.62, .80, .20, '#9fd62e', '#e8f060', '#fff2a0', '#b8ff2a', [((.215 * x, -.30, .335), .118, ((.35, -1, .42) if x > 0 else (-.95, -.75, -.28)), '#ff9a2a', .40, (.12 if x > 0 else .34), '#7f9f2a') for x in (1, -1)], [(-.42, .7, 0), (-.62, 1.0, 0), (-.98, .8, 0), (-.55, 1.0, 1), (-.80, 1.8, 1)], 0, 1.0)
for i in range(13): a = g.uniform(0, TAU); y = g.uniform(-.55, .02); q = V(math.cos(a) * .3, y, .20 + .15 * abs(math.sin(a))); P(ball(V(q[0] * 1.15, y, .20 + .10 * math.sin(a)), g.uniform(.02, .042), 'violet', 6, 4))
for x in (1, -1):
    for j, a in enumerate((35, 5, -28)): d = unit(V(1.0 * x, .35, math.sin(math.radians(a)))); P(at(leaf(.34 - .03 * j, .17, 'violet', .30, .3, 4, 'pink', .55, 0, .015), V(.32 * x, -.10, .10), frame2(d, V(0, -1, .3)) @ frame2((0, -1, 0), (0, 0, 1)).T))
o = r.head['tong']; parts.append((lock([o + V(0, .30, .02), o + V(.03, .0, .05), o + V(.10, -.16, -.02), o + V(.15, -.19, -.24), o + V(.17, -.15, -.46)], [.24, .26, .25, .23, .07], [.07, .07, .06, .055, .03], (0, -.2, 1), 'violet', 'pink', 9, .3, 6), 'tong')); parts += [(glow(ball(o + V(*c), k, '#c8ff3a', 7, 5), None, .15), 'tong') for c, k in (((.17, -.15, -.52), .055), ((.16, -.14, -.66), .035))]
# d: the newborn
KD = .95; P = head_('d', KD, 1.35, .62, .15, '#ff9ccc', '#ffc8dc', '#fff0d0', '#ffe27a', [((.175 * x, -.36, .235), .125, (.30 * x, -1, .10), '#3fc8e8', 1.0, .10, '#ff9ccc') for x in (1, -1)], [(-1.02, 1.2, 0)], 0, 1.10, (1000, 420))
for x in (1, -1): P(at(leaf(.30, .16, 'coral', .2, .3, 4, 'yellow', .55, 0, .015), V(.27 * x, -.10, .14), frame2(unit(V(1.0 * x, .3, .35)), V(0, -1, .3)) @ frame2((0, -1, 0), (0, 0, 1)).T)); s = ball((0, 0, 0), .137, '#f088bc', 11, 8); s.p = s.p + V(.175 * x, -.36, .235); parts.append((at(s, DH, (0, 0, 0), KD), 'dlid'))
# the egg on the back, in its nest of reeds; its lid, a crack all round where it will part
def egg_(low):
    n = 26; A = np.arange(n) * TAU / n; zig = lambda a: .10 + .085 * np.where(np.arange(n) % 2 == 0, 1, -1) * (1 + .3 * np.sin(a * 3)); er = lambda z: .60 * np.sqrt(np.clip(1 - (z / (.66 if z > 0 else .58)) ** 2, 0, 1)) * (1 - .12 * max(z, 0)); Z = np.linspace(-.56, 0, 7) if low else np.linspace(0, .655, 8); R_ = []; zz = zig(A)
    for i, z in enumerate(Z): t = i / (len(Z) - 1); h = np.where(True, z + (zz * t ** 2 if low else zz * (1 - t) ** 2), 0); rad = np.array([er(v) for v in h]); R_.append(np.stack([np.cos(A) * rad, np.sin(A) * rad, h], 1))
    if low: In = [np.stack([q[:, 0] * .90, q[:, 1] * .90, q[:, 2]], 1) for q in (R_[-1], R_[-3], R_[1])]; s = loft(R_ + In, '#fff0d0', (True, True))
    else: In = [np.stack([q[:, 0] * .90, q[:, 1] * .90, q[:, 2] * .97], 1) for q in (R_[-2], R_[3], R_[0])]; s = loft(In + R_, '#fff0d0', (True, True))
    s = crisp(s, 45); q = s.p; dye(s, '#ffb48a', ss(-.1, -.5, q[:, 2]) * .7); spots(s, 'coral', 2, 4.2, .34, .05, .9); spots(s, 'violet', 8, 6.0, .16, .04, .8); return s
KE = 1.12; parts += [(at(egg_(True), EC, (0, 0, 0), KE), 'egg'), (at(egg_(False), EC, (0, 0, 0), KE), 'cap')]
for i in range(18): a = i / 18 * TAU; b_ = a + .75; k = .78 + .08 * (i % 3); parts.append((pipe([EC + V(math.cos(a) * k, math.sin(a) * k, -.42 + .10 * (i % 2)), EC + V(math.cos((a + b_) / 2) * (k + .06), math.sin((a + b_) / 2) * (k + .06), -.28), EC + V(math.cos(b_) * k, math.sin(b_) * k, -.36 + .06 * (i % 3))], [.06, .075, .03], 5, 4, ('straw', 'leafdark', 'amber')[i % 3]), 'chest'))
o = r.one(parts, reach=.42)
# ---------------------------------------------------------------- movements
D0 = {'a': V(0, .45, 1), 'b': V(.85, .15, .75), 'c': V(-.85, .15, .75), 'd': V(.12, .35, 1)}
HOME = {'a': (V(0, -2.05, 4.95), 10, 0, 0, 5), 'b': (V(1.95, -1.75, 4.25), 0, 10, 4, 2), 'c': (V(-1.95, -2.05, 3.55), 6, -8, -7, 12), 'd': (V(.90, -.30, 5.62), 14, 6, 6, 6)}
def bez(P, n=26): t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 3 * P[0] + 3 * t * (1 - t) ** 2 * P[1] + 3 * t * t * (1 - t) * P[2] + t ** 3 * P[3]
def path(p, n, to, pitch, yaw, end=None, d0=None):
    b = place(p, n + '1'); L = NB[n][2]; a0 = unit(glob(p, 'chest') @ (D0[n] if d0 is None else V(*d0))); to = np.asarray(to, float); v = to - b; to = b + unit(v) * min(np.linalg.norm(v), L * .965); hf = ypr(pitch, yaw, 0) @ V(0, -1, 0); e = unit(hf + V(0, 0, .55)) if end is None else unit(V(*end)); lo, hi = .02, 5.0
    for _ in range(13): s = (lo + hi) / 2; C_ = bez([b, b + a0 * s, to - e * s, to]); l = np.linalg.norm(np.diff(C_, axis=0), axis=1).sum(); lo, hi = (s, hi) if l < L else (lo, s)
    return bez([b, b + a0 * lo, to - e * lo, to], 70)
def neck(p, n, to, pitch=0, yaw=0, roll=0, jaw=4, end=None, d0=None):
    """a neck laid so that its head's joint is at `to`, the head turned so in the world"""
    C_ = path(p, n, to, pitch, yaw, end, d0); follow(p, NK[n], C_, [rz(yaw * (i + 1) / 6) @ V(1, 0, 0) for i in range(6)], (1, 0, 0)); p.R[n + 'h'] = glob(p, n + '6').T @ ypr(pitch, yaw, roll); p.rot(n + 'j', jaw)
def mixp(A, B, k): return tuple(lerp(np.asarray(a, float), np.asarray(b, float), k) if i == 0 else a + (b - a) * k for i, (a, b) in enumerate(zip(A, B)))
def body(p, x=0, y=0, z=0, pitch=0, yaw=0, roll=0): p.move('chest', x, y, z); p.rot('chest', pitch, yaw, roll)
def arm(p, s, dx=0, dy=0, dz=0, pitch=0, yaw=0): x = 1 if s == 'L' else -1; p.foot(('u' + s, 'l' + s, 'h' + s), V(1.68 * x + dx * x, -1.10 + dy, .20 + dz), pitch, yaw * x, 0, (1.0 * x, .8, .55))
def tail(p, u, amp=.35, turns=1, wave=4.6, up=0.0, fl=8, still=1.0):
    b = place(p, 'belly'); s = np.linspace(0, 6.4, 90); z = np.interp(s, [0, .95, 1.85, 2.65, 3.4, 4.1, 4.75, 5.4, 6.4], [b[2], .98, .66, .51, .41, .31, .23, .17, .14]); g_ = ss(.2, 3.2, s); w = np.sin(TAU * (u * turns - s / wave)); C_ = np.stack([b[0] * (1 - ss(0, 2.2, s)) + amp * g_ * w * still, b[1] + s * .985, z + up * g_ * (.5 + .5 * np.sin(TAU * (u * turns - s / wave + .2)))], 1); follow(p, TAIL, C_)
    for s_, x in (('L', 1), ('R', -1)): p.rot('fl' + s_, 0, 0, fl * S_(u * turns, .1 * x))
def inside(p):
    """the fourth coiled up in its egg: where its neck lies, where its head"""
    G = glob(p, 'egg'); c = place(p, 'egg') + G @ V(0, 0, .46); A = np.linspace(0, TAU * 1.70, 90); C_ = np.stack([.32 * np.sin(A), .32 * np.cos(A) - .12, np.linspace(-1.55, -.08, 90)], 1) @ G.T + c; return C_, c + G @ V(0, .06, -.22), G @ rx(-90)
def fourth_(p, k, st=None, lid=0.0, hop=0.0):
    """k 0 in the egg, 1 out of it; st as in HOME; lid 1: eyes shut"""
    st = st or HOME['d']; to, pi, ya, ro, jw = st[:5]; Ci, ph, Mh = inside(p)
    if k <= 0: follow(p, NK['d'], Ci, (0, 0, 1), (1, 0, 0), Ci[0]); setw(p, 'd1', Ci[0]); setw(p, 'dh', ph, Mh); p.move('dlid', 0, 0, 0); return
    C_ = path(p, 'd', to, pi, ya); C_ = lerp(Ci, C_[np.linspace(0, len(C_) - 1, len(Ci)).round().astype(int)], k); follow(p, NK['d'], C_, [rz(ya * (i + 1) / 6) @ V(1, 0, 0) for i in range(6)], (1, 0, 0), C_[0]); setw(p, 'd1', C_[0]); G6 = glob(p, 'd6'); e = place(p, 'd6') + G6 @ (r.head['dh'] - r.head['d6']); M = orth(Mh * (1 - k) + ypr(pi, ya, ro) * k) if 0 < k < 1 else ypr(pi, ya, ro); setw(p, 'dh', lerp(ph, e, float(ss(.1, .7, k))), M); p.rot('dj', jw); p.move('dlid', 0, .16 * (1 - lid), .03 * (1 - lid)); h = place(p, 'dh'); kc = float(ss(.0, .35, k)); c0 = place(p, 'cap'); G0 = glob(p, 'cap'); Mc = M @ R(-17, 10, 0); setw(p, 'cap', lerp(c0, h + M @ V(.02, .02, .38), kc) + V(0, 0, hop), orth(G0 * (1 - kc) + Mc * kc))
def pose(p, a=None, b=None, c=None, **kw):
    for n, st in (('a', a), ('b', b), ('c', c)): neck(p, n, *(st or HOME[n])[:5], **kw.get('k' + n, {}))
def tong(p, u, k=1.0): p.rot('tong', 8 * S_(u, .1) * k, 0, 9 * S_(u) * k); p.rot('bell', 0)
def ring_(p, a, b=0.0):
    """the bell hangs down whatever the neck does, and swings"""
    p.R['bell'] = glob(p, 'a1').T @ rx(a) @ ry(b)
def both_(name, secs, f, loop=True, only=None):
    """f(u, p, four) poses all and gives what the fourth does (or None: at home)"""
    for four in ((0, 1) if only is None else (only,)):
        def h(u, p, four=four):
            st = f(u, p, four); st = st if isinstance(st, dict) else {'st': st}; e = st.get('egg', 0); p.rot('egg', 0, 0, e) if not four else None; fourth_(p, four, st.get('st'), st.get('lid', 0.0))
        r.clip(name + ('_4' if four else ''), secs, h, loop)
W = lambda u, a, t=1: S_(u * t, a) - S_(0, a)      # a sway that is nought at the clip's beginning
def off(n, x=0, y=0, z=0, pi=0, ya=0, ro=0, jw=0, k=1.0): H = HOME[n]; return (H[0] + V(x, y, z) * k, H[1] + pi * k, H[2] + ya * k, H[3] + ro * k, H[4] + jw * k)
def breath_(p, u, t=2, k=1.0): w = W(u, 0, t); body(p, 0, 0, .05 * w * k, -1.2 * w * k, 0, 1.2 * W(u, 0) * k); return w
def idle(u, p, four):
    w = breath_(p, u); arm(p, 'L'); arm(p, 'R'); tail(p, u, .42, 1); q = bump(u, .20, .28, .50); s = bump(u, .55, .63, .90)
    A = off('a', .22 * W(u, 0), -.10 * W(u, .1), .09 * w - .25 * q, 3 * W(u, .1, 2) + 16 * q, 10 * W(u, .0) - 46 * q + 26 * s, 3 * W(u, .2), 2 * w + 15 * q); B = off('b', .16 * W(u, .2), .12 * W(u, .3), .10 * W(u, .1, 2) + .22 * q, -14 * q + 3 * W(u, 0, 2) + 12 * s, 28 * q - 34 * s, 4 * W(u, .3), 3 + 3 * W(u, 0, 2)); C_ = off('c', -.10 * W(u, .4) - .28 * q, -.15 * W(u, .1), .13 * W(u, .3, 2) - .55 * q, -16 * q, 14 * W(u, .2) + 26 * q - 20 * s, -10 * W(u, .1) - 8 * q, 5 * W(u, .1, 4) + 6 * q); pose(p, A, B, C_); tong(p, u * 2); ring_(p, 3 * w, 5 * S_(u))
    e = 7 * math.sin(u * TAU * 14) * bump(u, .62, .70, .80); return {'egg': e, 'st': off('d', .20 * W(u, .1), 0, .10 * W(u, 0, 2), 8 * W(u, 0, 2), 34 * bump(u, .1, .2, .42) - 40 * bump(u, .5, .6, .85), 10 * W(u, .2), 8 * bump(u, .62, .68, .80)), 'lid': bump(u, .44, .455, .47) + bump(u, .90, .915, .93)}
both_('idle', 4.8, idle)
def go(name, secs, stride, duty, ph, lift, hop, lean, swing, low):
    def f(u, p, four):
        run_ = lean > 0; c = S_(u, .12); body(p, swing * .13 * S_(u, .25) * (not run_), 0, hop * (bump(u, duty * .9, (1 + duty) / 2 - .02, 1.02) if run_ else .5 * S_(u * 2, .1)) - .06, (lean * S_(u, .02) if run_ else 1.5 * S_(u * 2, .3)), swing * 4 * S_(u, .0) * (not run_), swing * 4.5 * S_(u, .25) * (not run_))
        for s, a in zip('LR', ph): y, z, q = step(u, a, stride, lift, duty, 18, -26); arm(p, s, .10 * z, -y - .10, z, q)
        tail(p, u, .60 if not run_ else .28, 1, 3.6 if not run_ else 4.6, .0 if not run_ else .34, 22 if run_ else 12); tt = 2 if not run_ else 1; k = 1.0 if not run_ else 1.6
        for n, a in (('a', .0), ('b', .18), ('c', -.16)): x = {'a': 0, 'b': 1, 'c': -1}[n]; L_ = V(-.25 * x, -.75, -1.15) * low * (1.0 if n == 'a' else .75); neck(p, n, *off(n, *(L_ + V(.18 * S_(u, a) * (not run_), .14 * k * S_(u * tt, a + .1), .13 * k * S_(u * tt, a))), 5 * S_(u * tt, a + .3) + 4 * low, 7 * S_(u, a + .1) * (not run_) - 6 * x * low, 4 * S_(u, a), (10 + 5 * S_(u * tt, a)) * low + 2 * S_(u * tt, a)))
        tong(p, u, 2.2 if run_ else 1.2); ring_(p, (24 if run_ else 9) * S_(u * tt, .1), 6 * S_(u)); return {'egg': 3 * S_(u * 2), 'st': off('d', 0, .35 * low + .12 * S_(u * tt, -.1), -.25 * low + .14 * k * S_(u * tt, -.12), 9 * S_(u * tt, .1), 8 * S_(u), 9 * S_(u, .1), 14 * low)}
    both_(name, secs, f); print('    %s: %.2f m/s keeps the hands still' % (name, stride / (duty * secs)))
go('walk', 1.80, 1.45, .60, (0, .5), .34, .06, 0, 1.0, 0.0); go('run', 1.0, 2.10, .45, (0, .07), .60, .42, 11, 0, 1.0)
def lean_(p, u, g, d, tw=0): body(p, 0, .22 * g - .30 * d, .10 * g - .16 * d, -7 * g + 9 * d, tw, 0); arm(p, 'L'); arm(p, 'R'); tail(p, u, .25 * float(1 - ss(.8, 1, u)) * float(ss(0, .2, u)), 1)
def attack(u, p, four):
    """the king's bite, from high, down before him"""
    g_ = key(u, (0, 0), (.30, 1), (.38, 1.05), (.47, 0), (1, 0)); d = bump(u, .40, .48, .92); lean_(p, u, g_, d); pose(p, mixp(off('a', 0, .75 * g_, .35 * g_, -8 * g_, 0, 0, 30 * bump(u, .12, .36, .475)), (V(0, -3.35, 1.15), 42, 0, 0, 5), d), off('b', .25 * d, .2 * d, .1 * g_ + .1 * d, 10 * d, -22 * d), off('c', -.15 * d, .25 * d, -.1 * g_, 4 * d, 24 * d, -8 * d, 8 * d)); tong(p, u * 2, 1.5); ring_(p, 20 * g_ - 26 * d); return off('d', 0, .2 * g_ - .2 * d, -.15 * d, 14 * d, 0, 0, 14 * d)
both_('attack', 1.6, attack, False); print('    attack (fire head bites) lands at .77 s')
def attack2(u, p, four):
    """the lady snaps, then the toad"""
    g1, d1 = bump(u, .04, .24, .34), bump(u, .27, .335, .58); g2, d2 = bump(u, .30, .50, .60), bump(u, .52, .59, .92); body(p, .10 * d1 - .10 * d2, -.12 * (d1 + d2), -.08 * (d1 + d2), 4 * (d1 + d2) - 3 * g1, -9 * d1 + 9 * d2, 4 * d1 - 4 * d2); arm(p, 'L'); arm(p, 'R'); tail(p, u, .3 * bump(u, 0, .4, 1), 1)
    pose(p, off('a', -.35 * d1 + .35 * d2, .35 * (d1 + d2), .05, 8 * (d1 + d2), 14 * d1 - 14 * d2), mixp(off('b', .1 * g1, .65 * g1, .25 * g1, -6 * g1, 0, 0, 34 * g1), (V(.62, -3.45, 1.55), 30, -16, 12, 4), d1), mixp(off('c', -.1 * g2, .65 * g2, .30 * g2, -8 * g2, 0, 0, 36 * g2), (V(-.55, -3.35, 1.30), 26, 18, -16, 4), d2)); tong(p, u * 2, 1.5); ring_(p, 0, 14 * d1 - 14 * d2); return off('d', .1 * d2, 0, 0, 10 * (d1 + d2), -16 * d1 + 16 * d2)
both_('attack2', 1.7, attack2, False); print('    attack2 lands twice: frost head .57 s, venom head 1.0 s')
def cast(u, p, four):
    """all of them roar at once, up on both arms"""
    g_ = key(u, (0, 0), (.24, -.6), (.42, 1), (.76, .95), (1, 0)); a, l = max(g_, 0), max(-g_, 0); sh = .03 * math.sin(u * 150) * a; body(p, sh, .10 * a, .28 * a - .22 * l, -10 * a + 6 * l); arm(p, 'L', .12 * a); arm(p, 'R', .12 * a); tail(p, u, .3 * a, 1); pose(p, off('a', sh * 2, -.10 * a, .45 * a - .7 * l, -34 * a + 26 * l, 0, 0, 32 * a), off('b', .45 * a, 0, .35 * a - .5 * l, -30 * a + 24 * l, 22 * a, 8 * a, 30 * a), off('c', -.45 * a, 0, .45 * a - .4 * l, -28 * a + 20 * l, -20 * a, -10 * a, 30 * a)); tong(p, u * 6, 2 * a); ring_(p, 0, 22 * S_(u * 3) * a); return {'egg': 8 * math.sin(u * 60) * a, 'st': off('d', 0, 0, .25 * a - .3 * l, -26 * a + 20 * l, 0, 8 * a, 26 * a)}
both_('cast', 1.8, cast, False)
def slam(u, p, four):
    """the king's neck goes up like a tree and comes down like one"""
    g_ = key(u, (0, 0), (.42, 1), (.50, 1.03), (.565, 0), (1, 0)); d = key(u, (0, 0), (.505, 0), (.57, 1), (.76, 1), (1, 0)); bo = .16 * bump(u, .57, .61, .66); body(p, 0, .35 * g_ - .45 * d, .30 * g_ - .34 * d + bo * .4, -14 * g_ + 12 * d); arm(p, 'L', .10 * d, 0, .0); arm(p, 'R', .10 * d, 0, .0); tail(p, u, .2 * bump(u, 0, .5, 1), 1, up=.3 * bump(u, .56, .60, .72))
    pose(p, mixp(off('a', 0, 1.35 * g_, .85 * g_, -30 * g_, 0, 0, 14 * g_), (V(0, -3.95, .42 + bo), 6, 0, 0, 14), d), off('b', .55 * d + .1 * g_, .45 * g_ + .5 * d, .35 * d, 16 * d, -30 * d, 0, 8 * d), off('c', -.55 * d - .1 * g_, .45 * g_ + .5 * d, .55 * d, 14 * d, 30 * d, 0, 16 * d), ka={'d0': (0, .45 - 1.0 * d, 1 - .55 * d), 'end': tuple(lerp(V(0, -.6, 1), V(0, -1, -.12), d))}); tong(p, u * 3, 1.5); ring_(p, 26 * g_ - 40 * d); return off('d', 0, .3 * g_ - .1 * d, .1 * d, 18 * d, 0, 0, 16 * d)
both_('head_slam', 2.4, slam, False); print('    head_slam lands at 1.37 s')
SEC = 3.0
def breathe(n, far, low):
    """one head draws breath till .95 s, blows from 1.05 to 2.40 s from its right to its left; the others lean out of the way"""
    x0 = {'a': 0, 'b': 1, 'c': -1}[n]
    def f(u, p, four):
        t = u * SEC; i_ = key(t, (0, 0), (.80, 1), (.95, 1.05), (1.08, 0), (3, 0)); o_ = key(t, (0, 0), (.93, 0), (1.08, 1), (2.40, 1), (3.0, 0)); sw = float(-1 + 2 * ss(1.10, 2.35, t)) * o_; sh = .02 * math.sin(t * 55) * o_; body(p, 0, .24 * i_ - .16 * o_, .14 * i_ - .10 * o_, -7 * i_ + 5 * o_, 9 * sw); arm(p, 'L'); arm(p, 'R'); tail(p, u, .3 * bump(u, 0, .5, 1), 1); st = {}
        for m in 'abc':
            x = {'a': 0, 'b': 1, 'c': -1}[m]
            if m == n: st[m] = mixp(off(m, -.25 * x * i_, .75 * i_, .30 * i_, -16 * i_, 0, 0, 12 * i_), (V(x0 * .55 + .75 * sw + sh, -2.70 - far, low), 22, 40 * sw, 6 * sw, 30), o_)
            else: s = (1 if x > x0 else -1); w = o_ * (1 if m != 'a' else .8); st[m] = off(m, s * .45 * w, .50 * w + .2 * i_, .25 * w * (1 if m != 'c' else -.6), 6 * w, -s * 34 * w + 8 * sw, s * 8 * w, 4 * w + 3 * i_)
        pose(p, st['a'], st['b'], st['c']); tong(p, u * 3, 1.5); ring_(p, 14 * i_ - 10 * o_, 8 * sw); return off('d', .1, .25 * o_, .1 * o_, 14 * o_, 18 * sw, 0, 20 * bump(t, 1.2, 1.8, 2.5))
    return f
for name, n, far, low in (('fire_breath', 'a', .15, 3.0), ('frost_breath', 'b', .0, 2.8), ('venom_breath', 'c', .0, 2.3)): both_(name, SEC, breathe(n, far, low), False)
print('    fire_breath, frost_breath, venom_breath: from 1.05 to 2.40 s, sweeping from its right to its left')
def hit(u, p, four): g_ = key(u, (0, 0), (.22, 1), (.5, .45), (1, 0)); body(p, .05 * g_, .18 * g_, -.06 * g_, -6 * g_, 5 * g_, 3 * g_); arm(p, 'L'); arm(p, 'R'); tail(p, u, .2 * g_, 1); pose(p, off('a', .15 * g_, .55 * g_, .05 * g_, -22 * g_, 16 * g_, 10 * g_, 24 * g_), off('b', .25 * g_, .35 * g_, .05 * g_, -16 * g_, 18 * g_, 14 * g_, 22 * g_), off('c', -.15 * g_, .45 * g_, -.15 * g_, -14 * g_, -14 * g_, -16 * g_, 22 * g_)); tong(p, u, 3 * g_); ring_(p, 24 * g_); return {'egg': 9 * g_, 'st': off('d', .1 * g_, .4 * g_, 0, -18 * g_, 10 * g_, 12 * g_, 20 * g_)}
both_('hit', .63, hit, False)
def death(u, p, four):
    """the toad drops first, the lady swoons, the king roars once more and falls like a mast; the little one last"""
    s = float(ss(.10, .46, u)) - .05 * bump(u, .46, .50, .56); w = S_(u * 4) * bump(u, 0, .15, .4); body(p, .08 * w, -.10 * s, -.72 * s, 3 * s, 0, 5 * s + 4 * w); arm(p, 'L', .50 * s, .15 * s, 0, 0, -24 * s); arm(p, 'R', .55 * s, .05 * s, 0, 0, -24 * s); tail(p, u, .35 * float(1 - ss(.4, .9, u)) + .10, 1)
    c = key(u, (0, 0), (.08, 0), (.30, 1), (.34, .94), (.38, 1), (1, 1)); b = float(ss(.24, .58, u)); r0 = bump(u, .28, .50, .62); a = key(u, (0, 0), (.54, 0), (.74, 1), (.78, .95), (.83, 1), (1, 1)); pose(p, mixp(off('a', 0, .5 * r0, .30 * r0 - .3 * s, -40 * r0, 0, 0, 34 * r0), (V(.35, -3.80, .36), -2, 8, 24, 16), a), mixp(off('b', .45 * bump(u, .1, .32, .5), .4 * bump(u, .1, .32, .5), .1, -34 * bump(u, .1, .3, .52), 0, 24 * b, 20 * bump(u, .1, .3, .6)), (V(3.05, -2.25, .30), -4, 40, 62, 8), b), mixp(HOME['c'], (V(-2.75, -2.75, .36), 0, -26, -40, 26), c), ka={'d0': (0, .45 - .9 * a, 1 - .75 * a)}, kb={'d0': tuple(lerp(D0['b'], V(1, -.1, .35), b))}, kc={'d0': tuple(lerp(D0['c'], V(-1, -.3, .35), c))}); tong(p, u * 2, 1 - s); ring_(p, 0, 10 * w); e = float(ss(.62, .92, u)); return {'egg': 0, 'st': mixp(off('d', 0, .1, -.55 * s, 12 * s, 24 * S_(u * 2) * float(1 - e), 0, 10 * bump(u, .1, .5, .8)), (V(2.75, .75, .40), 4, 58, 34, 10), e), 'lid': float(ss(.80, .95, u))}
both_('death', 3.2, death, False)
def hatch(u, p):
    """the egg shakes and all three look round at it; at 1.1 s it cracks; out by 2.2 s; its eyes open at 2.4 s; from 2.9 s all four roar"""
    t = u * 4.2; lk = key(t, (0, 0), (.50, 1), (2.3, 1), (2.75, 0), (4.2, 0)); ro = key(t, (0, 0), (2.65, 0), (3.0, 1), (3.55, .95), (4.2, 0)); sk = bump(t, .15, .9, 1.25); e = 11 * math.sin(t * 34) * sk; body(p, 0, .1 * ro, .22 * ro + .05 * lk, -8 * ro); arm(p, 'L', .1 * ro); arm(p, 'R', .1 * ro); tail(p, u, .3 * bump(u, 0, .5, 1), 1); pose(p, off('a', -.35 * lk, .45 * lk, .40 * lk + .45 * ro, 26 * lk - 34 * ro, -128 * lk, 0, 9 * lk + 30 * ro), off('b', .10 * lk + .35 * ro, .75 * lk, .30 * lk + .3 * ro, 22 * lk - 30 * ro, 112 * lk + 14 * ro, 0, 6 * lk + 28 * ro), off('c', -.10 * lk - .35 * ro, .80 * lk, .85 * lk + .4 * ro, 14 * lk - 28 * ro, -118 * lk - 10 * ro, 12 * lk, 20 * lk + 18 * ro)); tong(p, u * 6, 1.5); ring_(p, 0, 16 * S_(u * 5) * ro)
    p.rot('egg', e * .4, 0, e); k = float(ss(1.10, 2.20, t)); wob = 26 * S_(t * .9) * bump(t, 2.3, 2.5, 2.8); fourth_(p, k, off('d', 0, 0, .15 * bump(t, 1.8, 2.2, 2.6) + .25 * ro, -26 * ro, wob, 10 * bump(t, 2.3, 2.5, 2.8), 26 * ro + 8 * bump(t, 2.35, 2.5, 2.7)), 1 - float(ss(2.35, 2.50, t)), .22 * bump(t, 1.08, 1.18, 1.45))
r.clip('fourth', 4.2, hatch, False); print('    fourth: the egg cracks at 1.1 s, out at 2.2, eyes open 2.4, all roar 2.9 to 3.6 s')
for n in 'abcd': k = {'a': 1.30, 'b': 1.16, 'c': 1.14, 'd': .95}[n]; r.marks['mouth_' + n] = (n + 'h', tuple(r.head[n + 'h'] + V(0, -.80 * k, -.02)))
for q in ('', '_4'):
    at45(r, 'attack' + q, .48); retime(r, 'attack2' + q, [(0, 0), (.45, .335), (.68, .59), (1, 1)], 1.8); at45(r, 'head_slam' + q, .567); at45(r, 'cast' + q, .42); [at45(r, n + '_breath' + q, .35) for n in ('fire', 'frost', 'venom')]
print('    attack2: the frost head at .81, the venom head at 1.22 of 1.80 s; breaths blow from .45 to .82 of the clip'); whole(r); r.save(OUT)
