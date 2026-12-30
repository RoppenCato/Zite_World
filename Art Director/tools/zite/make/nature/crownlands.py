"""nature/crownlands: the gardens and the lake of Aurenhal; warm afternoon, white, turquoise and gold. python tools/zite/bl.py tools/zite/make/nature/crownlands.py [names] [trial]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grow import *
MAKE = {}
GREEN = ('#2a4690', '#16807c', '#38b070', '#84d468', '#c0ea74'); MOSS = '#8cc25a'; TUFT = ('#1f8a68', '#9ade68'); BARK = '#7a5670'
def rain(C_, n, l, seed, cols, w=.17, gap=.26):
    """twigs of blossom that rain from a crown"""
    L = []; g = rng(seed)
    for p, d in on_puffs(C_, n, seed, -.8, .15, .97):
        k = g.rand(); h = l * g.uniform(.6, 1.2); m = max(3, int(h / gap)); u = (np.arange(m) + .5) / m; q = p + V(d[0], d[1], 0) * (.45 * np.sqrt(u))[:, None] - V(0, 0, 1) * (u * h)[:, None] + g.normal(0, .02, (m, 3)); D = np.array([V(math.cos(j * 2.5 + k * 9) * .7, math.sin(j * 2.5 + k * 9) * .7, -.8) for j in range(m)]); f = kites(q, D, [unit(V(d[0], d[1], .6))] * m, w * 1.1, w * 1.5, np.array([mix(cols[0], cols[1], v) for v in u]), np.array([mix(cols[1], cols[2], v) for v in u]), .5, .1, .9, k=k, blunt=.4); f.w = np.repeat(.4 + .6 * u, 5); L.append(f)
    return fuse(L)
def blossom_a():      # white as a sail, rose in its depth: a broad bowl
    P = [(0, 0, 0), (.25, 0, 1.2), (.05, .05, 2.6), (-.2, 0, 3.9)]; B = [(.62, 12, 30, 2.7, .22, (1.75, 1.65, 1.1)), (.68, 192, 30, 2.6, .22, (1.75, 1.65, 1.1)), (.72, 100, 34, 2.3, .19, (1.6, 1.5, 1.05)), (.74, 282, 34, 2.3, .19, (1.6, 1.5, 1.05)), (.95, 50, 62, 1.7, .16, (1.7, 1.6, 1.15))]
    return tree(401, P, [.46, .36, .32, .22], B, ('#7a4fae', '#d46aa8', '#ffa6c4', '#ffdbe0', '#fff6ea'), 1150, .50, BARK, 6, 1.35, 850, [(-.3, 0, 6.6, 1.9, 1.8, 1.35)], tops=.1, shape='round', aspect=.8, moss=MOSS)
MAKE['blossom_a'] = blossom_a
def blossom_b():      # it rains: a weeping one, bent like a dancer
    P = [(0, 0, 0), (-.35, 0, 1.4), (.1, .05, 3.0), (1.0, 0, 4.6), (1.3, 0, 6.0)]; B = [(.62, 185, 36, 2.3, .20, (1.45, 1.35, .95)), (.76, 95, 30, 2.0, .17, (1.4, 1.3, .9)), (.78, 270, 30, 2.0, .17, (1.4, 1.3, .9)), (.86, 0, 24, 1.7, .16, (1.4, 1.3, .9))]
    return tree(402, P, [.44, .33, .29, .24, .15], B, ('#7a3f9e', '#d04a94', '#ff78a8', '#ffa6bc', '#ffd4cc'), 900, .46, BARK, 6, 1.3, 850, [(1.1, 0, 6.9, 1.8, 1.7, 1.25)], tops=.1, shape='round', aspect=.8, moss=MOSS, more=lambda b, C_: rain(C_, 40, 2.1, 402, ('#d8559c', '#ff8ab4', '#ffd0dc')))
MAKE['blossom_b'] = blossom_b
def blossom_c():      # tall, three clouds one above the other, each to its own side; gold and peach
    P = [(0, 0, 0), (.3, 0, 1.6), (-.25, 0, 3.5), (.2, 0, 5.4), (.1, 0, 6.9)]; B = [(.44, 5, 22, 2.4, .20, (1.7, 1.5, .85)), (.58, 188, 24, 2.1, .18, (1.6, 1.45, .85)), (.56, 95, 26, 1.6, .15, (1.3, 1.2, .75)), (.60, 278, 26, 1.7, .15, (1.35, 1.2, .75)), (.78, 20, 34, 1.4, .14, (1.35, 1.25, .8))]
    return tree(403, P, [.44, .34, .28, .20, .12], B, ('#8a4aa0', '#e0688c', '#ff9c84', '#ffc89a', '#fff0b8'), 1150, .46, BARK, 6, 1.3, 850, [(.05, 0, 7.9, 1.55, 1.45, 1.05)], tops=.14, shape='round', aspect=.8, moss=MOSS)
MAKE['blossom_c'] = blossom_c
def patches(s, seed, cols=('#e8e0b8', '#a9b98a', '#c9a88a')):      # a plane tree's bark: plates of cream, green and rose
    for i, c in enumerate(cols): n = noise(s.p[:, 0] * 1.6 + seed + i * 9, s.p[:, 1] * 1.6, s.p[:, 2] * .9 + i * 5); dye(s, c, ss(.52, .60, n) * .85)
    return s
def plane(seed, P, R, B, top, cols, roots):
    s = None
    def more(b, C_): g = rng(seed); L = []; [L.extend([ribbon([p, p - V(0, 0, .45)], .03, '#6fae6a', '#6fae6a', pol(i * 50), (.5, .8), .3, False), ball(p - V(0, 0, .55), .13, '#d8c85a', 5, 4)]) for i, (p, d) in enumerate(on_puffs(C_, 11, seed, -.8, -.3, .95))]; o = fuse(L); o.w[:] = .8; return o
    w = Wood(seed); w.limb([(P[0][0], P[0][1], -.6)] + P, [R[0], *R], n=18); w.roots(roots, R[0], 1.8, seed, 1.0, 20, thick=.44); C_ = []
    for t, yaw, up, l, r, pf in B: q = bow(along(P, t), yaw, up, l, .4, .08); w.limb(q, [r, r * .74, r * .52, r * .26], r * .8, 8); C_.append((*(q[-1] + [0, 0, pf[2] * .25]), *pf))
    C_ += top; b = patches(w.skin(1100, '#cdbfa6', 'cream', '#8d7f9a', None, 5, .4, .08, .15, MOSS, .2, .5), seed); s = fuse([b, cloud(C_, cols, 1200, .84, seed, tops=.12), more(b, C_)]); s.hand = dict(sun=.24); return s
def plane_a(): return plane(411, [(0, 0, 0), (.15, 0, 2.2), (-.15, .1, 4.8), (.1, 0, 7.6)], [.66, .54, .48, .32], [(.56, 8, 26, 4.2, .32, (2.4, 2.2, 1.5)), (.62, 188, 26, 4.0, .32, (2.4, 2.2, 1.5)), (.66, 98, 30, 3.4, .27, (2.2, 2.0, 1.45)), (.68, 276, 30, 3.4, .27, (2.2, 2.0, 1.45)), (.90, 45, 48, 2.6, .23, (2.1, 2.0, 1.5)), (.92, 225, 48, 2.6, .23, (2.1, 2.0, 1.5))], [(.1, 0, 10.9, 2.6, 2.5, 1.9)], GREEN, 7)
MAKE['plane_a'] = plane_a
def plane_b(): return plane(412, [(0, 0, 0), (-.35, 0, 2.0), (-.2, .1, 4.4), (.7, 0, 6.8), (1.0, 0, 8.8)], [.68, .56, .48, .36, .24], [(.44, 178, 34, 4.4, .34, (2.4, 2.2, 1.6)), (.62, 350, 20, 3.6, .30, (2.3, 2.1, 1.4)), (.66, 85, 28, 3.2, .26, (2.1, 2.0, 1.4)), (.70, 262, 26, 3.4, .26, (2.2, 2.0, 1.4)), (.88, 140, 46, 2.4, .2, (2.0, 1.9, 1.5))], [(1.2, 0, 11.0, 2.5, 2.4, 2.0), (-3.6, .2, 9.4, 1.6, 1.5, 1.2)], ('#2f4a92', '#208a70', '#5cba5c', '#a8dc60', '#e0ee78'), 7)
MAKE['plane_b'] = plane_b
CYP = ('#1f3a80', '#14686c', '#249068', '#58bc68', '#a4e07c')
def cypress_a():
    C_ = [(.20 * math.cos(i * 2.3), .20 * math.sin(i * 2.3), 1.5 + i * 1.22, 1.02 * k, .98 * k, 1.45 * (.6 + .4 * k)) for i, k in enumerate((.74, .96, 1.0, .94, .82, .66, .48))] + [(.05, 0, 9.9, .30, .30, 1.1)]; return tree(421, [(0, 0, 0), (.05, 0, 2), (0, 0, 5), (0, 0, 9)], [.28, .22, .16, .05], [], CYP, 1500, .46, BARK, 6, .7, 420, C_, droop=-1.6, out=.28, aspect=.46, tops=.1, heart=.86, sides=7, shape='kite', moss=MOSS)
MAKE['cypress_a'] = cypress_a
def cypress_b():      # bent at the tip, two small flames at its hip
    C_ = [(.10 * i * .5 + .16 * math.cos(i * 2.5), .16 * math.sin(i * 2.5), 1.4 + i * 1.15, .92 * k, .88 * k, 1.35 * (.6 + .4 * k)) for i, k in enumerate((.80, 1.0, .98, .86, .72, .56))] + [(.55, 0, 8.3, .36, .36, 1.0), (.95, 0, 9.5, .22, .22, .85), (-.95, -.10, 3.4, .52, .50, 1.35), (.92, .20, 2.6, .48, .46, 1.20), (-1.12, -.10, 4.8, .28, .28, .9), (1.02, .22, 3.8, .24, .24, .8)]; return tree(422, [(0, 0, 0), (.0, 0, 2), (.15, 0, 5), (.5, 0, 8.6)], [.28, .22, .16, .05], [], ('#213f86', '#17746c', '#2c9c62', '#6cc664', '#b2e67a'), 1650, .44, BARK, 6, .7, 420, C_, droop=-1.6, out=.28, aspect=.46, tops=.1, heart=.86, sides=7, shape='kite', moss=MOSS)
MAKE['cypress_b'] = cypress_b
# ---------------------------------------------------------------- the gardens
WHITE = '#efe6dc'
def leafy(s, n, cols, size, seed, sway=.35, aspect=.72):
    """leaves over a clipped form: s its smooth heart (any skin)"""
    s.normals(); T = s.p[s.f]; ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); ok = T[:, :, 2].mean(1) > .02; g = rng(seed); cum = np.cumsum(ar * ok); u = (np.arange(n) + g.uniform(.1, .9, n)) / n * cum[-1]; i = np.searchsorted(cum, u); a, b = np.sqrt(g.rand(n)), g.rand(n); w = np.stack([1 - a, a * (1 - b), a * b], 1); p = (T[i] * w[:, :, None]).sum(1); d = unit((s.n[s.f[i]] * w[:, :, None]).sum(1)); z0, z1 = s.p[:, 2].min(), s.p[:, 2].max(); K = np.array([lab(C(c)) for c in cols]); X = np.linspace(0, 1, len(K)); pick = lambda t: unlab(np.stack([np.interp(t, X, K[:, j]) for j in range(3)], 1)); lvl = lambda p, d: np.clip(.12 + .30 * p[:, 2] / z1 + .55 * ss(-.5, .95, d @ unit((-.35, -.35, .87))), 0, 1); s.c = pick(lvl(s.p, s.n) * .6 + .14); s.w[:] = 0; D = unit(unit(np.cross(d, g.normal(size=d.shape))) + d * .30 - [0, 0, .15]); ln = size * g.uniform(.8, 1.25, n); return fuse([s, strokes(p + d * .02 - D * ln[:, None] * .45, D, d, ln * aspect, ln, pick(np.clip(lvl(p, d) + g.normal(0, .07, n), 0, 1)), 'blunt', sway=sway * .6, k=g.rand(n), tipk=.45)])
def hedge():
    n = 7; X = np.linspace(-1.5, 1.5, n); o = np.array([(-.40, -.35), (.40, -.35), (.42, .02), (.44, .40), (.42, .82), (.24, 1.02), (-.24, 1.02), (-.42, .82), (-.44, .40), (-.42, .02)]); b = loft(np.array([[(x, y * (1 + .05 * math.sin(i * 2.1)), z * (1 + .03 * math.sin(i * 1.7)) if z > 0 else z) for y, z in o] for i, x in enumerate(X)]), 'leaf'); b.f = b.f if (np.cross(b.p[b.f[0, 1]] - b.p[b.f[0, 0]], b.p[b.f[0, 2]] - b.p[b.f[0, 0]]) @ (b.p[b.f[0]].mean(0) - [b.p[b.f[0]].mean(0)[0], 0, .35])) > 0 else b.f[:, ::-1]; s = leafy(b, 270, GREEN, .27, 431); hit = onto(b); g = rng(3); L = [s]
    for i in range(8): x = -1.25 + i * .357; sd = (-1, 1, 0)[i % 3]; q = hit((x, sd * 3, g.uniform(.45, .8)), (0, -sd, 0)) if sd else hit((x, g.uniform(-.2, .2), 3), (0, 0, -1)); L.append(at(head('star', .085, ('white', '#fff0b8')[i % 2], 'amber', i, n=5), q[0] + q[1] * .05, aim(unit(q[1] + [0, 0, .3])))); L[-1].w[:] = .2
    return fuse(L), dict(sun=.24)
MAKE['hedge_a'] = hedge
def topiary():      # a hare clipped out of box, sitting up on its white ring and listening to the city
    f = Field((-1, -1.1, -.2), (1, 1.1, 2.7), .045); f.ell((0, .14, .66), (.42, .48, .52), .1); f.ell((0, .28, .48), (.50, .50, .40), .12); f.ell((.34, .06, .42), (.20, .36, .30), .08); f.ell((-.34, .06, .42), (.20, .36, .30), .08); f.ell((0, -.08, 1.08), (.25, .27, .30), .12); f.ell((0, -.20, 1.50), (.31, .35, .30), .06); f.ell((0, -.52, 1.42), (.18, .15, .14), .06); f.limb((.14, -.10, 1.70), (.30, .02, 2.38), .11, .12, .05, .7, (0, 1, 0)); f.limb((-.14, -.10, 1.70), (-.36, -.06, 2.16), .11, .12, .05, .7, (0, 1, 0)); f.limb((-.36, -.06, 2.16), (-.66, -.16, 2.06), .115, .08, .03, .7, (0, 1, 0)); f.limb((.17, -.26, .92), (.12, -.52, .80), .10, .09, .05); f.limb((-.17, -.26, .92), (-.12, -.52, .80), .10, .09, .05); f.ell((.24, -.40, .25), (.14, .30, .12), .05); f.ell((-.24, -.40, .25), (.14, .30, .12), .05); f.ell((0, .86, .50), (.19, .19, .19), .03); b = f.mesh(760); s = leafy(b, 620, GREEN, .115, 433, .15); hit = onto(b); e = [at(ball((0, 0, 0), .05, '#ff8ab8', 6, 4), (0, -.67, 1.47))]
    for x in (.24, -.24): q = hit((x * 6, -1.1, 1.62), V(-x * 5.0, .80, -.05)); e.append(at(head('star', .085, 'white', '#4a3a7a', 1, n=5), q[0] + q[1] * .05, aim(q[1]))) if q is not None else None
    r = turn([(.92, -.4), (.95, .08), (.90, .20), (.80, .20), (.78, .10), (0, .12)], 16, WHITE); r = crisp(r, 40); dye(r, '#f3c25a', ss(.165, .19, r.p[:, 2]) * (np.hypot(r.p[:, 0], r.p[:, 1]) > .79)); dye(r, '#4f7a4a', (np.hypot(r.p[:, 0], r.p[:, 1]) < .79) * 1.0); bow_ = [at(kites([(0, 0, 0)] * 2, [(1, 0, .25), (-1, 0, .25)], [(0, -1, .1)] * 2, .19, .28, '#1fa8b8', '#6ff0e4', .7), (0, -.40, 1.17)), at(button(.05, .05, 'gold', None, 5), (0, -.42, 1.17), (90, 0, 0))]; s = fuse([s, e, r, bow_]); s.w *= ss(.2, 1.2, s.p[:, 2]); return s, dict(sun=.24)
MAKE['topiary_a'] = topiary
def rosebush_a(): return bush([(-.08, 0, .56, .66, .62, .58), (.50, -.08, .40, .48, .46, .44), (-.58, .08, .36, .46, .44, .40), (.06, -.46, .32, .44, .38, .36)], GREEN, 165, .28, 441, heads=[head('rose', .175, c, 'amber', i) for i, c in enumerate(('#e8325a', '#ff5a7a', '#c8286a'))], nh=15)
MAKE['rosebush_a'] = rosebush_a
def rosebush_b():      # a little rose tree: a ball upon a stem
    puffs = [(0, 0, 1.02, .42, .42, .38), (.20, -.14, .92, .28, .28, .26), (-.22, .06, .94, .28, .28, .26)]; L = [cloud(puffs, GREEN, 170, .22, 442, sides=6, sway=.5, low=-.8)]
    for i, (p, d) in enumerate(on_puffs(puffs, 15, 443, -.45, 1, 1.02)): L.append(at(head('rose', .14, ('white', '#fff0c8', '#ffd98a')[i % 3], 'amber', i), p, aim(unit(d + [0, 0, .3])))); L[-1].w[:] = .5
    s = pipe([(0, 0, -.35), (.03, 0, .2), (-.02, .01, .5), (0, 0, .85)], [.06, .045, .04, .045], 6, 5, BARK, ends=(None, None)); return fuse(L + [s, blades((0, 0, 0), 9, .22, .05, TUFT, seed=4, spread=.3)]), dict(sun=.24)
MAKE['rosebush_b'] = rosebush_b
def flowerbed_a():      # a round bed in a white ring: gold in the middle, turquoise, white
    r = crisp(turn([(1.0, -.4), (1.02, .06), (.97, .17), (.85, .17), (.82, .08), (.45, .20), (0, .26)], 18, WHITE), 40); q = np.hypot(r.p[:, 0], r.p[:, 1]); dye(r, '#f3c25a', ss(.14, .165, r.p[:, 2]) * (q > .84) * .9); dye(r, '#3f8a5a', (q < .84) * 1.0); L = [r]; g = rng(5)
    for rad, m, hs, hh in ((.70, 15, [head('star', .13, 'white', 'amber', i, n=5) for i in (1, 2)], .24), (.47, 10, [head('cup', .145, c, '#fff0b0', 3) for c in ('#26c4cc', '#4fd8e4')], .40), (.20, 5, [head('tulip', .098, c, 'orange', 5) for c in ('#ffcf3a', '#ffb52e')], .56)):
        for i in range(m): a = i / m * 360 + g.uniform(-7, 7) + rad * 90; p = pol(a, 0, rad); z = np.interp(rad, [0, .45, .82], [.26, .20, .08]); e = p * 1.10 + V(0, 0, z + hh * g.uniform(.85, 1.1)); k = g.rand(); L.append(ribbon([p + V(0, 0, z - .05), e], .03, '#1f7a60', '#6cc868', pol(a + 90), (0, .8), k, False)); h = copy(hs[i % len(hs)]); h.k[:] = k; h.w[:] = .8; L.append(at(h, e, R(0, 0, a) @ R(0, 22 if rad > .3 else 6, 0) @ R(0, 0, g.uniform(0, 90))))
    for i in range(16): a = i * 137.5; q = .15 + .6 * math.sqrt(i / 16); p = pol(a, 0, q) + V(0, 0, .12); L.append(ribbon([p, p + pol(a, 55, .14), p + pol(a, 35, .27)], [.03, .11, .02], '#1f7a60', '#7cd070', pol(a + 180, 40), (0, .6), i / 16, True))
    return fuse(L), BLOOM
MAKE['flowerbed_a'] = flowerbed_a
def flowerbed_b():      # a wave of three colours, no ring
    g = rng(6); L = []; m = ball((0, 0, -.08), (1.12, .62, .22), '#3f9a58', 12, 5, .10, 3); L.append(m); hs = [[head('pompom', .115, c, n=5) for c in ('#ff8ab8', '#ffb4d0')], [head('star', .14, 'white', 'amber', i, n=5) for i in (1, 2)], [head('cup', .135, c, 'orange', 3) for c in ('#ffc83a', '#ffdc5a')]]
    for j in range(3):
        for i in range(8):
            x = -.92 + i * .26 + g.uniform(-.04, .04); y = -.34 + j * .33 + .13 * math.sin(x * 3.2) + g.uniform(-.03, .03); e_ = max(0, 1 - (x / 1.12) ** 2 - (y / .62) ** 2)
            if e_ < .05: continue
            z = .20 * math.sqrt(e_) - .06; hh = (.20, .28, .38)[j] * g.uniform(.9, 1.15); a = math.degrees(math.atan2(y - .1, x)); e = V(x, y, z + hh) + pol(a, 0, .05); k = g.rand(); L.append(ribbon([V(x, y, z - .06), e], .03, '#1f7a60', '#6cc868', pol(a + 90), (0, .8), k, False)); h = copy(hs[j][i % 2]); h.k[:] = k; h.w[:] = .8; L.append(at(h, e, R(0, 0, a) @ R(0, 20, 0) @ R(0, 0, g.uniform(0, 90))))
    for i in range(18): a = i * 20 + g.uniform(-8, 8); p = V(math.cos(math.radians(a)) * 1.02, math.sin(math.radians(a)) * .55, -.02); L.append(ribbon([p, p + pol(a, 50, .14), p + pol(a, 25, .28)], [.03, .12, .02], '#1f7a60', '#7cd070', pol(a + 180, 40), (0, .6), i / 18, True))
    return fuse(L), BLOOM
MAKE['flowerbed_b'] = flowerbed_b
def reeds():      # by the lake: blades and yellow flags
    g = rng(451); L = [blades(scatter(7, .34, 451), 22, 1.45, .07, ('#1f8a78', '#a0e070'), .24, 451, .12, 3, .8)]; L[0].p[:, 2] -= .12
    for i, p in enumerate(scatter(5, .30, 452)): a = i * 80.0; h = g.uniform(1.15, 1.6); k = g.rand(); e = p + pol(a, 0, .10) + V(0, 0, h); L += [ribbon([p - V(0, 0, .3), p + V(0, 0, h * .5), e], .032, '#1f8a78', '#8cd070', pol(a + 90), (0, .8), k, False)]; b = fuse([kites([(0, 0, 0)] * 3, [pol(j * 120, -12) for j in range(3)], [(0, 0, 1)] * 3, .15, .21, '#ffb02e', '#ffe45a', .6, .1, 1), kites([(0, 0, .02)] * 3, [pol(j * 120 + 60, 66) for j in range(3)], [-pol(j * 120 + 60) * .6 + [0, 0, .5] for j in range(3)], .09, .19, '#ffd84a', '#fff4b0', .6, .1, 1)]); b.a[:] = .88; b.w[:] = .85; b.k[:] = k; L.append(at(b, e, R(0, 0, a) @ R(0, 18, 0)))
    return fuse(L), BLOOM
MAKE['reeds_a'] = reeds
MAKE['lily_a'] = lambda: (fuse([at(pad(.44, 21, '#1f9a80', '#8ce08a'), (-.26, .12, 0)), at(pad(.34, 22, '#1f8a88', '#6cd8b0'), (.42, .26, .01)), at(pad(.26, 23, '#1f9a80', '#a8e88a'), (.30, -.40, 0)), at(pad(.17, 24, '#1f8a88', '#6cd8b0'), (-.18, -.48, 0)), at(waterlily(.29, '#fff4e0', '#ffc33d', 4, .85, .4), (0, -.10, .03)), at(waterlily(.15, '#7ae8e4', '#ffe08a', 5, .8, .4), (.44, .28, .05))]), dict(ao=.4, low=.1, sun=.25, edge=.15))
def white(L, seed, vein=None):
    o = []
    for i, (z, p, r, t, m) in enumerate(L): o.append(tones(at(rock(z, seed + i, C(WHITE), t, 9, .07, MOSS, m, .25, edge=31, light='#fffaf0'), (*p, 0), r if isinstance(r, tuple) else (0, 0, r)), seed + i, .04))
    b = fuse(o)
    if vein: n = np.abs(noise(b.p[:, 0] * vein + seed, b.p[:, 1] * vein, b.p[:, 2] * vein * 1.6) - .5); glow(b, '#ffcf5a', .55, ss(.035, .008, n) * ss(.75, .4, b.n[:, 2]))
    return b
def rock_a(): b = white([((1.5, 1.2, 1.15), (0, 0), (0, -12, 0), 520, .34), ((.65, .55, .45), (.80, -.38), 40, 150, .4)], 461); return fuse([b, crack(b, [(-.45, .10), (-.34, .30), (-.40, .46), (-.22, .62), (-.24, .80), (-.05, .92)], .055), crack(b, [(-.22, .62), (-.02, .60), (.12, .70)], .04), skirt(b, 6, 1, .26, TUFT, [head('star', .10, '#6fe0e4', 'amber', 1, n=6), head('star', .09, 'white', 'amber', 2, n=6)], 5, (180, 400))])
MAKE['rock_a'] = rock_a
def rock_b(): b = white([((1.0, .85, 1.6), (.1, .05), (4, 12, 10), 420, .32), ((.9, .7, .7), (-.65, -.1), (0, -9, 60), 280, .38), ((.4, .4, .3), (.35, -.7), 0, 110, .4)], 465); p, n = onto(b)((-.7, -.05, 9), (0, 0, -1)); return fuse([b, crack(b, [(.30, .15), (.18, .40), (.26, .60), (.08, .82), (.14, 1.05), (.05, 1.25)], .055), crack(b, [(.08, .82), (-.10, .92), (-.16, 1.08)], .04), at(bird(1.0, '#2fc4d0', '#fff0d0', 'orange'), p, (0, 0, -30)), skirt(b, 6, 2, .28, TUFT)])
MAKE['rock_b'] = rock_b
def rock_c(): b = white([((1.05, .95, .95), (0, 0), (6, 10, 30), 300, .36), ((.42, .36, .30), (-.52, -.30), 70, 100, .4)], 467); return fuse([b, crack(b, [(.05, .08), (.12, .28), (-.02, .42), (.06, .60), (-.04, .74)], .045), skirt(b, 5, 3, .24, TUFT, [head('star', .09, '#6fe0e4', 'amber', 1, n=6)], 3, (190, 390))])
MAKE['rock_c'] = rock_c
def boulder_a(): b = white([((3.3, 2.7, 3.0), (0, 0), (0, 9, 0), 900, .36), ((1.4, 1.2, 1.1), (-1.75, -.6), 30, 260, .4), ((.8, .7, .5), (1.4, -1.15), 60, 130, .4)], 469); return fuse([b, crack(b, [(-.75, .15), (-.50, .55), (-.62, .95), (-.25, 1.30), (-.30, 1.75), (.05, 2.05), (.02, 2.35)], .085), crack(b, [(-.25, 1.30), (.12, 1.42), (.30, 1.25), (.62, 1.38)], .06), crack(b, [(-.50, .55), (-.18, .45), (.02, .58)], .05), skirt(b, 9, 5, .36, TUFT, [head('star', .12, '#6fe0e4', 'amber', 1, n=6), head('cup', .11, '#ffdc5a', 'orange', 2)], 7, (170, 400))])
MAKE['boulder_a'] = boulder_a
if __name__ == '__main__': run('crownlands', MAKE)
