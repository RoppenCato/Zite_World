"""Things for the icons: bags, a scroll, the bottles of the elixirs (Robin, 2026-12-30: bags, scrolls, elixirs). See studio.py; painted by bags.py."""
from studio import *
from things_arms import torus, smooth_, star_, link
from things_fig import eyeball
from things_goods import liq, cork, bub, leaf_
def arc_(R_, a, b, z=0, y=0, n=20, sz=1.0): return [(math.cos(math.radians(t)) * R_, y, z + math.sin(math.radians(t)) * R_ * sz) for t in np.linspace(a, b, n)]
def sack(col, prof=None, folds=9, deep=.05, n=40, lean=.0, frill=.27, mouth=True, belly='#ffffff'):
    """a sack tied at its neck (z .24), folds running up into the tie"""
    prof = prof or [(.001, -.50), (.30, -.50), (.44, -.40), (.50, -.18), (.44, .04), (.28, .18), (.14, .25), (.19, .33), (frill, .44), (frill - .03, .455), (.12, .32), (.05, .28)]
    s = turn(prof, n, col, bump=lambda a, z: deep * (np.sin(a * folds + z * 3) + .4 * np.sin(a * folds * 2.3 + 1)) * ss(-.45, .22, z)); s.p[:, 0] += lean * ss(-.4, .5, s.p[:, 2]); s.n = None; s.normals(); a = np.arctan2(s.p[:, 1], s.p[:, 0]); f = np.sin(a * folds + s.p[:, 2] * 3); dye(s, dusky(C(col), .8), ss(.1, -1, f) * .5 * ss(-.45, .1, s.p[:, 2])); dye(s, dusky(C(col), .6), ss(-.30, -.52, s.p[:, 2]) * .6); return s
def tie(col='rope', z=.245, r=.155, w=.032, lean=0, ends=True, mat=None):
    L = [pipe([(math.cos(t) * r + lean * .85, math.sin(t) * r, z + dz + .012 * math.sin(t * 2)) for t in np.linspace(0, TAU, 22)], w, 7, 40, col) for dz in ((-.022, .022) if w < .04 else (0,))]
    if ends: L += [pipe([(.03 + lean, -r, z), (x, -r - .10, z - .06), (x * 1.9, -r - .13, z - .26)], w * .8, 6, 12, col) for x in (.10, -.07)] + [ball((.02 + lean, -r - .01, z), (w * 1.9, w * 1.6, w * 1.7), col, 10, 8)]
    return [gloss(q, .4) if mat == 'gloss' else met(q, col, .3) if mat == 'metal' else q for q in L]
def front(s, x, z): 
    """the place on a skin right before (x, z), and how it faces there"""
    from mathutils.bvhtree import BVHTree
    h = BVHTree.FromPolygons(s.p.tolist(), s.f.tolist()).ray_cast(Vector((x, -3, z)), Vector((0, 1, 0)))
    if h[0] is None: raise ValueError('nothing there')
    return np.array(h[0]), np.array(h[1])
def on(s, L, r=.012, col='#7a4a3a', out=.004, sub=4):
    q = [front(s, x, z)[0] + V(0, -out, 0) for x, z in smooth_(np.array([(x, 0, z) for x, z in L]), sub)[:, [0, 2]]]; return pipe(q, r, 5, len(q), col)
def patch(s, x, z, w, h, col, st='#fff0d0', a=0):
    P_ = [(-w, -h), (w, -h), (w, h), (-w, h)]; c, d = math.cos(math.radians(a)), math.sin(math.radians(a)); g = lambda u, v: (x + u * c - v * d, z + u * d + v * c); N = np.array([[front(s, *g(u, v))[0] + V(0, -.012, 0) for v in np.linspace(-h, h, 5)] for u in np.linspace(-w, w, 5)]); L = [cloth(N, col, .014)]
    for (u0, v0), (u1, v1) in zip(P_, P_[1:] + P_[:1]):
        for t in np.arange(.1, 1, .2): u, v = lerp(u0, u1, t), lerp(v0, v1, t); k = 1.18; m = .80; L.append(pipe([front(s, *g(u * k, v * k))[0] + V(0, -.018, 0), front(s, *g(u * m, v * m))[0] + V(0, -.024, 0)], .011, 4, 2, st))
    return L
def buckle(p, w=.09, h=.08, mat='gold'): x, y, z = p; return [met(pipe([(x - w, y, z - h), (x + w, y, z - h), (x + w, y, z + h), (x - w, y, z + h), (x - w, y, z - h)], .020, 6, 24), mat, .28), met(pipe([(x, y - .015, z + h), (x, y - .02, z - h * .7)], .014, 6, 3), mat, .28)]
@thing(view=(-22, 12), brush=.8)
def bag_flour():
    s = sack('#f3e4c2', folds=8, lean=.05); g = rng(3); w = [on(s, [(0, -.38), (.01, -.02)], .014, '#d08a2a')] + [gloss(at(ball((0, 0, 0), (.030, .022, .052), '#f0b03a', 10, 7), front(s, x * .055, z)[0] + V(0, -.014, 0), (0, x * 34, 0)), .4) for z in (-.24, -.16, -.08, .0) for x in (1, -1)] + [at(ball((0, 0, 0), (.028, .02, .05), '#f0b03a', 10, 7), front(s, 0, .06)[0] + V(0, -.012, 0))]
    pf = [ball((g.uniform(-.55, .55), g.uniform(-.55, -.2), -.49), (g.uniform(.04, .12), g.uniform(.04, .1), .03), '#fffaf0', 9, 6) for _ in range(9)]; return [s, tie('rope', lean=.045), w, patch(s, .27, -.24, .085, .075, '#e88a7a', a=-12), pf]
def satchel(col, flap, w=.52, h=.40, d=.17, dark=None):
    b = crisp(box((w * 2, d * 2, h * 2), .09, col, (3, 2, 3), (0, 0, -.12), belly=.05), 60); dye(b, dusky(C(col), .8), ss(-.1, -.55, b.p[:, 2]) * .6); return b
def flap_(w, drop, col, y=-.185, top=.30, sag=.0, round_=.5, n=13, m=9, thick=.03):
    N = []
    for u in np.linspace(-1, 1, n):
        dr = drop * (1 - round_ * abs(u) ** 2.6); r = [V(u * w, .10, top - .01), V(u * w, -.06, top + .025)] + [V(u * w * (1 - .02 * t), y - .02 * math.sin(math.pi * t), top - dr * t) for t in np.linspace(.0, 1, m)]; N.append(smooth_(r, 2))
    s = cloth(np.array(N), col, thick); return s
def seam(w, drop, col, y=-.215, top=.30, round_=.5, k=.90, r=.010):
    L = []
    for u in np.linspace(-1, 1, 31)[::1]: dr = drop * (1 - round_ * abs(u) ** 2.6); L.append((u * w * k, top - dr * .93))
    o = []; P = np.array(L)
    for i in range(0, len(P) - 1, 2): a, b = P[i], P[i] + (P[i + 1] - P[i]) * .9; o.append(pipe([(a[0], y, a[1]), (b[0], y, b[1])], r, 4, 2, col))
    return o
@thing(view=(-24, 12), brush=.4)
def bag_moon():
    b = satchel('#2f3f9a', None); f = flap_(.54, .56, '#3f56c8'); dye(f, '#6f8af0', ss(0, .34, f.p[:, 2]) * .5)
    A = np.radians(np.linspace(52, 308, 22)); o_ = [(math.cos(t) * .19, math.sin(t) * .19) for t in A]; B_ = np.radians(np.linspace(295, 65, 18)); c = o_ + [(math.cos(t) * .150 + .085, math.sin(t) * .165) for t in B_]
    m = gloss(glow(at(crisp(slab(c, .05, .010, '#fff4d0'), 40), (-.04, -.235, -.04), (0, -14, 0)), None, .12), .2); st = [gloss(glow(at(crisp(slab(star_(5, r_, r_ * .45), .03, .006, '#fff6c8'), 30), (x, -.235, z)), None, .1), .2) for x, z, r_ in ((.14, .02, .05), (-.32, .10, .036), (.33, .13, .036), (.26, -.04, .026))]; sp = [pipe([(-.50, .02, .10), (-.62, .0, .48), (-.30, .02, .80), (.18, .03, .80), (.60, .02, .50), (.50, .02, .10)], .042, 8, 40, '#8a6ae0', flat=.5, up=(0, 1, 0))]; return [b, gloss(f, .35), seam(.54, .56, '#dfe8ff'), m, st, sp, [met(at(torus(.055, .016), (x, 0, .13)), 'silver') for x in (.51, -.51)]]
@thing(view=(-26, 14), brush=.7)
def bag_saddle():
    L = [crisp(box((.98, .34, .74), .10, '#a85c2c', (3, 2, 3), (0, 0, -.14), belly=.06), 60)]; dye(L[0], '#6a3024', ss(-.1, -.55, L[0].p[:, 2]) * .6); f = flap_(.51, .50, '#c87a3c'); dye(f, '#e8a860', ss(.0, .34, f.p[:, 2]) * .55); L += [gloss(f, .4), seam(.51, .50, '#ffe2b0')]
    for x in (.27, -.27): L += [gloss(pipe([(x, -.05, .35), (x, -.225, .28), (x, -.25, .0), (x, -.24, -.36)], .062, 6, 16, '#7a3c28', flat=.32, up=(0, 1, 0)), .4), buckle((x, -.285, -.12), .085, .070, 'brass')]
    s = met(at(pipe([(math.cos(t) * .115, 0, math.sin(t) * .14) for t in np.radians(np.linspace(-60, 240, 24))], .030, 7, 30, flat=.7, up=(0, 1, 0)), (0, -.245, .06)), 'silver', .3); r_ = pipe([(-.44, .02, .40), (.44, .02, .40)], .135, 16, 14, '#d8584a', ends=('flat', 'flat'), bump=lambda t, a: .02 * np.sin(a * 6)); [dye(r_, c, (np.abs(np.abs(r_.p[:, 0]) - x) < .035)) for x, c in ((.12, '#ffe0a0'), (.30, '#3a7a9a'))]; return L + [s, r_, [met(at(torus(.142, .018), (x, .02, .40), (0, 0, 90)), 'brass') for x in (.25, -.25)]]
@thing(view=(-24, 12), brush=.5)
def bag_carpet():
    N = [(.36, .16, -.50), (.52, .24, -.40), (.56, .25, -.16), (.50, .19, .12), (.40, .09, .30), (.36, .05, .34)]; rows = [np.stack([np.sign(np.cos(A)) * np.abs(np.cos(A)) ** .62 * a, np.sign(np.sin(A)) * np.abs(np.sin(A)) ** .7 * b, A * 0 + z], 1) for a, b, z in N for A in [np.arange(48) / 48 * TAU]]
    s = loft(np.array([rows[0] * [.01, .01, 1]] + rows), '#b8304a', (True, True)); s = subdivide(s, 3); s.normals(); x, y, z = s.p.T; fr = 1; u, v = x * 7.0, z * 7.0; dm = np.abs((u + 100.5) % 1 - .5) + np.abs((v + 100.5) % 1 - .5); s.c = np.broadcast_to(C('#b8304a'), s.c.shape).copy(); dye(s, '#ffc04a', ss(.47, .42, dm) * ss(.24, .29, dm)); dye(s, '#2f9a9a', ss(.25, .21, dm)); dye(s, '#fff0c8', ss(.10, .07, dm)); band = ss(.04, .03, np.abs(z + .43)) + ss(.03, .02, np.abs(z - .20)); dye(s, '#3a2a7a', np.clip(band, 0, 1)); dye(s, '#4a1440', ss(-.36, -.52, z) * .5)
    fr = met(pipe([(-.42, -.05, .32), (-.40, -.055, .39), (.40, -.055, .39), (.42, -.05, .32)], .036, 8, 20), 'brass', .26); fb = met(pipe([(-.42, .05, .32), (-.40, .055, .39), (.40, .055, .39), (.42, .05, .32)], .036, 8, 20), 'brass', .26); cl = [met(ball((x, -.03, .455), .048, n=12, m=8), 'brass') for x in (.045, -.045)]; hd = pipe(arc_(.25, 172, 8, .41, 0, 20, .95), .036, 9, 30, '#7a3a28'); k = [met(ball((x * .245, 0, .425), (.05, .05, .055), n=10, m=8), 'brass') for x in (1, -1)]; ft = [met(ball((x * .34, y_, -.52), .05, n=10, m=7), 'brass') for x in (1, -1) for y_ in (.08, -.12)]; return [s, fr, fb, cl, gloss(hd, .35), k, ft]
def chest_(wood, band, iron='iron', lid=.0, r=.30, half=.52, dep=.34):
    """a small sea chest: staves, a round lid, bands of metal"""
    L = []
    for i in range(3): z = -.46 + .165 * i; L.append(crisp(box((half * 2, dep * 2, .155), .018, tone(C(wood), 1 - .06 * (i % 2)), (4, 1, 1), (0, 0, z + .08)), 40))
    A = np.radians(np.linspace(0, 180, 6))
    for i in range(5): a0, a1 = A[i], A[i + 1]; q = [(math.cos(a) * dep * k_, .06 + math.sin(a) * r * k_) for a, k_ in ((a0 + .02, 1), (a1 - .02, 1), (a1 - .02, .86), (a0 + .02, .86))]; s = loft(np.array([[(x, y, z) for y, z in q] for x in (-half, 0, half)]), tone(C(wood), 1.04 - .07 * (i % 2)), (True, True)); s.n = None; s.normals(); L.append(crisp(s, 30))
    for x in (-half + .06, half - .06):
        P_ = [(-dep - .012, -.47), (-dep - .012, .06)] + [(-math.cos(a) * (dep + .012), .06 + math.sin(a) * (r + .012)) for a in np.radians(np.linspace(10, 170, 14))] + [(dep + .012, .06), (dep + .012, -.47)]; o = np.array([0, -.1]); rg = []
        for y, z in P_: d = unit(np.array([y, z - .0]) if z > .06 else np.array([np.sign(y), 0])); rg.append([(x - .052, y, z), (x - .052, y + d[0] * .03, z + d[1] * .03), (x + .052, y + d[0] * .03, z + d[1] * .03), (x + .052, y, z)])
        q = loft(np.array(rg), iron, (True, True)); q.n = None; q.normals(); L.append(met(crisp(q, 40), iron, .36))
    return L
@thing(view=(-28, 16), brush=.6)
def bag_sailor():
    L = chest_('#2f7ab0', 'brass', 'brass'); L += [met(crisp(box((.17, .05, .20), .02, at_=(0, -.375, .02)), 40), 'gold', .28), ball((0, -.405, .03), (.022, .012, .03), 'ink', 8, 6)]
    for x in (1, -1): L.append(pipe([(x * .53, -.16, .02), (x * .62, -.10, -.14), (x * .64, 0, -.18), (x * .62, .10, -.14), (x * .53, .16, .02)], .034, 7, 24, 'rope', bump=lambda t, a: .10 * np.sin(a * 3 + t * 60)))
    an = [pipe([(-.27, -.365, .0), (-.27, -.365, -.34)], .022, 6, 6, '#fff0d0'), pipe([(-.40, -.365, -.24), (-.36, -.365, -.34), (-.27, -.365, -.38), (-.18, -.365, -.34), (-.14, -.365, -.24)], .022, 6, 14, '#fff0d0'), pipe([(-.34, -.365, -.05), (-.20, -.365, -.05)], .020, 6, 4, '#fff0d0'), at(torus(.036, .014, '#fff0d0', 14, 6), (-.27, -.365, .04))]; return L + an
@thing(view=(-20, 14), brush=.3, fin=False)
def bag_stars():
    s = sack('#3a2a9a', folds=10, lean=-.03, deep=.05); q = s.p; n_ = noise(q[:, 0] * 3 + 2, q[:, 1] * 3, q[:, 2] * 3); dye(s, '#8a3ad8', ss(.5, .8, n_) * .7); dye(s, '#1c1660', ss(.45, .2, n_) * .6); g = rng(7); st = []
    for i in range(22):
        x, z = g.uniform(-.40, .40), g.uniform(-.44, .10)
        try: p, n = front(s, x, z)
        except Exception: continue
        r_ = g.choice([.020, .028, .055], p=[.5, .32, .18]); st.append(gloss(glow(at(crisp(slab(star_(4 if r_ < .05 else 5, r_, r_ * .36), .012, .003, '#fff4c0'), 30), p + n * .008, aim(n) @ R(90, 0, 0)), None, .0), .2))
    up = [gloss(glow(at(crisp(slab(star_(5, r_, r_ * .45), .04, .008, c), 30), (x, -.05, z), (0, a, 0)), None, .05), .2) for x, z, r_, c, a in ((.02, .62, .12, '#fff0a0', 8), (-.22, .56, .065, '#a8f0ff', -20), (.22, .54, .075, '#ffb0f0', 24), (.10, .80, .05, '#fff6d0', 0), (-.12, .78, .045, '#ffd0ff', 12))]; return [gloss(s, .35), tie('gold', lean=-.03, w=.026, mat='metal'), st, up, [gloss(ball((x, -.285, -.035), .036, '#8af0ff', 10, 7), .1) for x in (.10,)] if 0 else None]
@thing(view=(-20, 12), brush=.1, fin=False)
def bag_gloop():
    f = Field((-.8, -.7, -.7), (.8, .7, .9), .017); f.ell((0, 0, -.12), (.50, .42, .36)); f.ell((-.22, -.05, .12), (.26, .24, .22), .12); f.ell((.26, 0, -.02), (.26, .30, .30), .12); f.chain([(-.24, 0, .22), (-.18, 0, .44), (.02, 0, .56), (.20, 0, .50)], [.13, .095, .085, .10], .08); f.chain([(.36, 0, -.26), (.56, 0, -.36), (.64, 0, -.26)], [.14, .09, .07], .08); [f.ell((x, -.30, z), (r_, r_, r_), .05) for x, z, r_ in ((.10, .02, .10), (-.30, -.18, .11), (.30, -.24, .09), (-.04, -.34, .10))]
    s = blob(f, 5000, '#5fd84a', 1); q = s.p; ramp(s, [(-.5, '#1f8a4a'), (-.1, '#4fd04a'), (.35, '#a8f06a'), (.6, '#e0ff9a')]); s.a[:] = .62; inn = [gloss(glow(q_, None, .5), .3) for q_ in (at(crisp(box((.13, .05, .17), .01, '#c87aff'), 30), (.02, -.415, .10), (10, 30, 0)), at(torus(.085, .026, 'gold', 16, 7), (.12, -.43, -.16), (10, 0, 20)), at(ball((0, 0, 0), .070, '#ff6a9a', 12, 9), (-.17, -.42, -.10)), at(gem(.24, .07, 5, 'cyan', seed=3, a=.2), (-.02, -.42, -.36), (0, 60, 0)))]; g = rng(2); b = [gloss(glow(ball((x, y, z), r_, '#eaffc0', 9, 7), None, .4), .05) for x, y, z, r_ in ((-.30, -.32, .14, .035), (.02, -.40, .08, .028), (.34, -.30, .10, .040), (-.14, -.42, -.24, .030), (.12, -.38, -.32, .024), (-.20, -.14, .40, .024))]
    dr = [gloss(glow(pipe([(x, -.18, -.40), (x, -.20, -.54), (x, -.20, -.60)], [.05, .03, .045], 8, 8, '#6fe04a'), None, .6), .1) for x in (-.26, .06, .30)]; return [gloss(s, .08), inn, b, dr, tie('#ff8ab0', .50, .115, .030, lean=-.10, ends=False), eyeball('#ffd84a', .13, .24, (-.30, -.34, .20), (.2, .1)) if 0 else None]
@thing(view=(-18, 12), brush=.2, fin=False)
def bag_vexweave():
    s = sack('#6a3ab0', folds=12, deep=.03, prof=[(.001, -.48), (.26, -.48), (.44, -.36), (.52, -.12), (.46, .08), (.28, .20), (.13, .26), (.17, .33), (.25, .42), (.22, .43), (.1, .32)]); W = []
    for a in np.radians(np.linspace(0, 330, 12)):
        L = []
        for t in np.linspace(.10, .36, 6): 
            try: L.append(front(s, math.cos(a) * t * 1.15, -.13 + math.sin(a) * t)[0] + V(0, -.004, 0))
            except Exception: break
        if len(L) > 2: W.append(gloss(glow(pipe(L, .007, 4, 10, '#f0e8ff'), None, .35), .2))
    for t in (.16, .24, .32):
        L = []
        for i in range(13): 
            for k_ in (0, .5):
                a = (i + k_) / 12 * TAU; q = t * (1 - .13 * (k_ > 0))
                L.append(front(s, math.cos(a) * q * 1.15, -.13 + math.sin(a) * q)[0] + V(0, -.005, 0))
        W.append(gloss(glow(pipe(L, .007, 4, 90, '#f0e8ff'), None, .35), .2))
    c = front(s, 0, -.13)[0]; sp = [gloss(ball(c + V(0, -.05, -.045), (.085, .075, .105), '#2a1a4a', 14, 10), .12), gloss(ball(c + V(0, -.055, .075), (.052, .05, .052), '#2a1a4a', 12, 8), .12), gloss(glow(at(crisp(slab([(0, .05), (.03, .0), (0, -.05), (-.03, 0)], .02, .004, '#ff4ab0'), 30), c + V(0, -.125, -.05)), None, .05), .1)] + [gloss(glow(ball(c + V(x, -.105, .09), .013, '#ff6ac8', 7, 5), None, .05), .1) for x in (.02, -.02)]
    for x in (1, -1):
        for i, a in enumerate((58, 22, -16, -50)): a = math.radians(a); d = V(math.cos(a) * x, 0, math.sin(a)); sp.append(gloss(pipe([c + V(x * .04, -.05, .03), c + d * .17 + V(0, -.12, .06), c + d * .30 + V(0, -.03, -.02)], [.018, .016, .008], 6, 12, '#3a2468'), .15))
    return [gloss(s, .3), W, sp, tie('#ffd0f8', w=.022, mat='gloss')]
@thing(view=(-20, 10), brush=.5)
def bag_ankhamet():
    s = sack('#e8d09a', folds=6, deep=.02, frill=.24); L = [gloss(s, .5)]; g = rng(4)
    for i in range(7):
        z = -.42 + i * .095; a = g.uniform(-9, 9); q = []
        for t in np.linspace(-1, 1, 22):
            x = t * (.46 - abs(z + .14) * .35); 
            try: q.append(front(s, x, z + math.tan(math.radians(a)) * x)[0] + V(0, -.004, 0))
            except Exception: pass
        if len(q) > 4: L.append(pipe(q, .044, 5, 26, ('#f4e2b4', '#dcc088', '#ead4a0')[i % 3], flat=.30, up=(0, 1, 0)))
    c = front(s, 0, -.12)[0] + V(0, -.05, 0); w_ = []
    for x in (1, -1):
        for i, (a, l) in enumerate(((36, .36), (18, .38), (0, .36), (-18, .30))): t = math.radians(a); d = V(math.cos(t) * x, 0, math.sin(t)); w_.append(gloss(pipe([c + d * .08, c + d * l * .6 + V(0, .02, .03), c + d * l + V(0, .06, .01)], [.03, .036, .016], 7, 10, ('#2fb8c0', '#2a5ad8', '#ffc33d', '#d8432e')[i], flat=.4, up=(0, 1, 0)), .15))
    sc = [met(ball(c + V(0, -.02, -.02), (.105, .06, .135), n=18, m=12), 'gold', .24), met(ball(c + V(0, -.03, .125), (.066, .05, .046), n=12, m=8), 'gold', .24), gloss(glow(ball(c + V(0, -.01, .235), (.072, .05, .072), '#ff6a2a', 16, 10), None, .2), .08), met(at(torus(.082, .014), c + V(0, -.01, .235)), 'gold')] + [met(pipe([c + V(0, -.082, .07), c + V(0, -.088, -.13)], .009, 5, 5), 'bronze')]; return L + w_ + sc + [tie('#2fb8c0', w=.03, mat='gloss'), [met(ball((x, -.30, z), .034, n=10, m=7), 'gold') for x, z in ((.19, -.02), (-.135, -.02))]]
@thing(view=(-30, 14), brush=.6)
def bag_dreadmoor():
    L = chest_('#3f6a6a', 'verdigris', 'verdigris'); L += [met(crisp(box((.19, .06, .22), .02, at_=(0, -.375, .02)), 40), 'verdigris', .4), gloss(glow(ball((0, -.41, .03), (.035, .016, .045), '#6affd8', 10, 7), None, .02), .1)]; g = rng(6)
    for x, y, z, r_ in ((-.38, -.35, -.30, .06), (-.28, -.355, -.36, .042), (-.44, -.35, -.20, .038), (.40, -.35, -.10, .055), (.33, -.355, -.02, .038), (.24, -.22, .30, .05), (-.10, -.12, .37, .042)): b = turn([(r_, 0), (r_ * .85, r_ * .6), (r_ * .42, r_ * .95), (.001, r_ * .75)], 10, '#e0e8d8', bump=lambda a, z_: .12 * np.sin(a * 5)); L.append(at(b, (x, y, z), aim((0, -1, .2 if z < .2 else 1.2))))
    for i, (x, l) in enumerate(((-.16, .62), (-.24, .44), (.12, .50), (.20, .70), (.46, .56), (-.52, .5))): s = cloth(np.array([[V(x + .03 * math.sin(t * 7 + i) + (v * .032 * (1 - t * .6)), -.385 - .03 * math.sin(t * 9 + i) if t > .30 else -.20 - .185 * t / .30, .37 - (.25 * t / .30 if t < .30 else .25 + (t - .30) * l * 1.1)) for v in (-1, 0, 1)] for t in np.linspace(0, 1, 14)]), ('#3fa84a', '#2f8a5a', '#8ac83a')[i % 3], .012); L.append(gloss(s, .25))
    L.append(gloss(glow(pipe([(-.52, -.355, .075), (.52, -.355, .075)], .018, 6, 6, '#6affd8'), None, .02), .1)); st = at(crisp(slab(star_(5, .13, .06), .05, .018, '#ff7a5a'), 60), (.34, -.40, -.33), (8, 20, 0)); return L + [gloss(st, .5)]
@thing(view=(-16, 10), brush=.1, fin=False)
def bag_zithrael():
    o = smooth_([(-.42, 0, .20), (-.50, 0, -.10), (-.34, 0, -.44), (0, 0, -.60), (.34, 0, -.44), (.50, 0, -.10), (.42, 0, .20)], 5)[:, [0, 2]]; top = [(.30, .16), (.20, .27), (.08, .15), (-.06, .26), (-.17, .14), (-.30, .25)]; s = slab(list(map(tuple, o)) + top, .22, .07, '#1a1240', bulge=.10); s = subdivide(s, 1); q = s.p; n_ = noise(q[:, 0] * 4, q[:, 1] * 4 + 3, q[:, 2] * 4); dye(s, '#4a2ab0', ss(.48, .75, n_) * .8); dye(s, '#0a0626', ss(.5, .25, n_) * .7); L = [gloss(s, .3)]; g = rng(9)
    for i in range(20):
        x, z = g.uniform(-.38, .38), g.uniform(-.50, .08)
        try: p, n = front(s, x, z)
        except Exception: continue
        r_ = g.choice([.012, .018, .034], p=[.55, .3, .15]); L.append(glow(at(crisp(slab(star_(4, r_, r_ * .3), .008, .002, ('#ffffff', '#c8b8ff', '#ffb8f0')[i % 3]), 30), p + n * .006, aim(n) @ R(90, 0, 0)), None, 0))
    L.append(gloss(glow(pipe([(x, -.10, z) for x, z in list(map(tuple, o))], .018, 6, 60, '#b06aff'), None, .1), .1)); e = front(s, 0, -.12)[0]; k = [met(pipe([e + V(math.cos(t) * .20, -.02, math.sin(t) * .115) for t in np.linspace(0, TAU, 30)], .022, 7, 50), 'silver', .24)]; ey = gloss(glow(ball(e + V(0, .0, 0), (.185, .05, .10), '#c85aff', 18, 12), None, .15), .06); pu = glow(ball(e + V(0, -.04, 0), (.030, .02, .085), '#12062a', 10, 8), None, .9); return L + k + [ey, pu, [gloss(glow(at(gem(h, .05, 5, 'violet', seed=i, a=.25), (x, -.02, z), (0, a, 0)), None, .3), .06) for i, (x, z, h, a) in enumerate(((-.42, .20, .32, -14), (.42, .20, .34, 12), (-.30, .20, .20, 8), (.31, .18, .22, -10)))]]
# ---------------------------------------------------------------- scroll
def _scroll(paper, rod, knob, rib):
    def f():
        W = .40; T = np.linspace(0, 1, 26); y = lambda t: -.06 + .07 * math.sin(math.pi * t); N = np.array([[V(u * W + .006 * math.sin(t * 31 + u * 5), y(t), .46 - .92 * t) for t in T] for u in np.linspace(-1, 1, 15)]); s = subdivide(cloth(N, paper, .012), 1); q = s.p; e = ss(.30, .40, np.abs(q[:, 0])); dye(s, tone(C(paper), .80, 1.4, -10), e * .7); L = [s]
        for z, sg in ((.46, 1), (-.46, -1)): r_ = pipe([(-W - .01, 0, z), (W + .01, 0, z)], .10, 22, 12, tone(C(paper), .96, 1.15), ends=('flat', 'flat')); dye(r_, tone(C(paper), .78, 1.4, -10), ss(.30, .41, np.abs(r_.p[:, 0])) * .7); L += [r_, [pipe([(x * (W + .01), 0, z), (x * (W + .10), 0, z)], .042, 10, 3, rod) for x in (1, -1)], [met(ball((x * (W + .135), 0, z), (.055, .062, .062), n=14, m=10), knob, .26) for x in (1, -1)]]
        L.append(gloss(pipe([(.24, -.115, .47), (.26, -.13, .30), (.235, -.10, .16)], .030, 5, 10, rib, flat=.25, up=(0, 1, 0)), .3)); return L
    return f
for n_, a_ in dict(scroll_=('#ffeec4', 'redwood', 'gold', '#d83a4a'), scroll_pure=('#fffdf6', '#dfe8ff', 'silver', '#8ad8ff')).items(): THINGS[n_] = dict(fn=_scroll(*a_), view=(-14, 8), roll=8, fov=24, brush=.4, fin=False, edge=.3)
# ---------------------------------------------------------------- elixirs
def _flask(col, met_='gold'):
    """a round flat flask, its belly free for a sign"""
    def f():
        b = liq([(.001, -.50), (.20, -.50), (.36, -.40), (.45, -.20), (.45, .0), (.34, .18), (.16, .28), (.105, .34), (.105, .52), (.14, .54), (.14, .59), (.001, .59)], col, 36, .50, sq=(1, .62)); rg = met(at(torus(.30, .030, n=44), front(b.s, 0, -.10)[0] * [0, 1, 0] + V(0, .035, -.10)), met_, .24); return [b, rg, met(at(torus(.125, .026, n=26), (0, 0, .36), (90, 0, 0)), met_), cork(.56, .105, .15), met(ball((0, 0, .76), (.07, .07, .06), n=12, m=8), met_), bub([(.30, -.20, .08, .030), (-.32, -.18, .02, .024), (.34, -.18, -.24, .026)]), [met(pipe([(x * .12, 0, .34), (x * .30, 0, .40), (x * .42, 0, .22), (x * .40, 0, .10)], [.024, .024, .022, .012], 7, 16), met_) for x in (1, -1)], met(turn([(.18, -.56), (.26, -.55), (.24, -.50), (.16, -.47)], 28, sq=(1, .7)), met_)]
    return f
for n_, c_ in dict(flask_red='#ff4a2e', flask_green='#4ae04a', flask_gold='#ffc02a', flask_sky='#5adcff').items(): THINGS[n_] = dict(fn=_flask(c_), view=(-16, 8), roll=0, fov=24, brush=.2, fin=False, edge=.3)
@thing(view=(-20, 10), roll=-8, brush=.2, fin=False)
def flask_gills():
    b = liq([(.001, -.46), (.22, -.46), (.40, -.30), (.44, -.06), (.36, .14), (.18, .26), (.11, .32), (.11, .46), (.15, .49), (.001, .49)], '#22c8c0', 30, .5); L = [b, cork(.46, .11), met(at(torus(.125, .024, n=24), (0, 0, .34), (90, 0, 0)), 'verdigris', .3)]
    for x in (1, -1):
        for i, (a, l) in enumerate(((48, .34), (20, .40), (-10, .36), (-38, .26))): t = math.radians(a); d = V(math.cos(t) * x, 0, math.sin(t)); o = V(x * .37, 0, -.05); L.append(gloss(pipe([o, o + d * l], [.020, .006], 6, 6, '#ff8a6a'), .3))
        A = np.radians(np.linspace(48, -38, 13)); N = np.array([[V(x * .34, 0, -.05) + V(math.cos(a) * x, 0, math.sin(a)) * r_ * (.33 + .06 * math.sin(a * 2 + 1) - .05 * abs(math.sin((a - A[0]) * 6.3))) for r_ in (0, .5, 1)] for a in A]); L.append(gloss(glow(cloth(N, '#ffb08a', .012), None, .7), .3))
    for i, x in enumerate((-.13, .0, .13)): L.append(on(b.s, [(x + .05, .08), (x - .02, -.06), (x + .04, -.20)], .016, '#0c6a7a', .002))
    return L + [bub([(.20, -.34, .02, .035), (-.26, -.30, .06, .026), (.24, -.30, -.18, .03), (.02, 0, .74, .05), (.12, 0, .86, .034), (-.07, 0, .92, .026)])]
@thing(view=(-20, 10), roll=-12, brush=.2, fin=False)
def flask_light():
    b = liq([(.001, -.48), (.18, -.48), (.29, -.36), (.29, -.08), (.20, .14), (.095, .26), (.095, .46), (.13, .49), (.001, .49)], '#c8f4ff', 28, .45); L = [b, cork(.46, .095), met(at(torus(.11, .022, n=24), (0, 0, .30), (90, 0, 0)), 'gold')]
    for x in (1, -1):
        for j, (n_, L0, z0, a0) in enumerate(((6, .52, .0, 52), (5, .36, -.02, 38))):
            for i in range(n_): a = math.radians(a0 - i * 17); l = L0 * (1 - .10 * i); o = V(x * .24, .03 - j * .04, z0 - .02 * i); d = V(math.cos(a) * x, 0, math.sin(a)); q = lock([o, o + d * l * .55 + V(0, 0, .02), o + d * l], [.03, .062, .05, .008], [.02, .022, .014, .004], (0, 1, 0), '#ffffff' if j else '#e8f4ff', '#9ad8ff', 6); L.append(gloss(q, .5))
    return L + [met(at(torus(.30, .022, n=34, sq=1), (0, 0, -.10), (90, 0, 0)), 'gold'), bub([(.10, -.24, -.2, .03), (-.08, -.25, -.30, .024)])]
@thing(view=(-20, 8), brush=.2, fin=False)
def flask_big():
    b = liq([(.001, -.60), (.30, -.60), (.56, -.42), (.66, -.12), (.58, .18), (.32, .36), (.14, .42), (.12, .50), (.16, .52), (.16, .56), (.001, .56)], '#ff7a2e', 34, .5, bump=lambda a, z: .035 * np.sin(a * 5) * ss(.35, -.1, z)); st = [met(at(pipe([(math.cos(t) * r_, math.sin(t) * r_, z) for t in np.linspace(0, TAU, 40)], .032, 6, 60, flat=.5, up=(0, 0, 1))), 'brass', .3) for r_, z in ((.655, -.24), (.655, .04))]; rv = [met(ball((math.cos(t) * .69, math.sin(t) * .69, z), .030, n=8, m=6), 'gold') for z in (-.24, .04) for t in np.radians((-150, -120, -90, -60, -30))]; return [b, st, rv, cork(.52, .12, .12), bub([(.30, -.52, -.12, .06), (-.22, -.58, -.05, .045), (.05, -.62, -.40, .05), (-.36, -.44, .14, .035)])]
@thing(view=(-24, 22), brush=.4, fin=False)
def cup_tiny():
    s = turn([(.001, -.40), (.34, -.40), (.70, -.30), (.74, -.27), (.68, -.27), (.62, -.285), (.50, -.315), (.42, -.335), (.34, -.35), (.001, -.35)], 48, '#38b8b0'); r_ = np.hypot(s.p[:, 0], s.p[:, 1]); dye(s, '#fff6e0', ss(.03, .02, np.abs(r_ - .68))); dye(s, '#2a8a9a', ss(.018, .008, np.abs(r_ - .56))); dye(s, '#fff6e0', ss(.40, .36, r_)); c = turn([(.001, -.33), (.09, -.33), (.16, -.24), (.19, -.10), (.205, -.08), (.19, -.085), (.165, -.16), (.001, -.16)], 28, '#ff3a88'); z = c.p[:, 2]; dye(c, '#fff6e0', ss(-.12, -.10, z)); hd = pipe([(.17, 0, -.13), (.29, 0, -.11), (.29, 0, -.22), (.14, 0, -.25)], .020, 7, 16, '#ff5a9a'); te = glow(turn([(.172, -.118), (.001, -.112)], 24, '#ffb04a'), None, .35); fl = [at(ball((0, 0, 0), (.030, .012, .030), '#fff6e0', 8, 6), (math.cos(t) * .165, math.sin(t) * .165, -.20)) for t in np.radians((-150, -115, -80, -45))]
    sp = met(at(spoon_big(), (.40, -.30, -.27), (0, 0, 0)), 'silver', .22); sg = [crisp(box((.13, .13, .13), .014, '#fffdf8', at_=(0, 0, 0)), 30)]; sg = [at(sg[0], (-.40, -.24, -.24), (6, 4, 24)), at(sg[0], (-.30, -.38, -.27), (0, 0, 50))]; return [gloss(s, .15), gloss(c, .12), gloss(hd, .12), gloss(te, .05), fl, sp, sg]
def spoon_big(): b = turn([(.001, -.02), (.085, .0), (.125, .035), (.11, .04), (.07, .015), (.001, .0)], 20, 'silver', sq=(.72, 1)); h = pipe([(0, .11, .03), (0, .34, .07), (0, .62, .16)], [.018, .016, .030], 8, 12, 'silver', flat=.5); return fuse([b, h])
@thing(view=(-20, 10), roll=8, brush=.2, fin=False)
def flask_firefly():
    b = liq([(.001, -.50), (.26, -.50), (.31, -.44), (.33, -.10), (.29, .12), (.13, .28), (.10, .32), (.10, .46), (.14, .48), (.14, .52), (.001, .52)], '#f0a010', 28, .62, deep='#b84a08'); d = [gloss(glow(pipe([(x, y, .47), (x * 1.25, y * 1.15, .30 - l * .4), (x * 1.6, y * 1.35, .22 - l)], [.030, .024, .036], 8, 10, '#ffb81e'), None, .4), .08) for x, y, l in ((.115, -.05, .16), (.05, -.12, .34), (-.035, -.125, .10))]
    def bug(p, a, k=1.0): return [at(q, p, (0, a, 0), k) for q in (glow(ball((0, 0, -.05), (.05, .045, .065), '#f4ff8a', 12, 8), None, .0), ball((0, 0, .03), (.036, .034, .038), '#4a2a4a', 10, 7), ball((0, 0, .075), (.028, .028, .026), '#6a3a5a', 9, 6), at(leaf(.15, .07, '#e8fbff', .1, .1, 4, None, .5, 0, .006), (.02, -.01, .04), (0, 62, 0)), at(leaf(.15, .07, '#e8fbff', .1, .1, 4, None, .5, 0, .006), (-.02, -.01, .04), (0, -62, 180)))]
    return [b, d, cork(.50, .10, .12), met(at(torus(.118, .022, n=24), (0, 0, .34), (90, 0, 0)), 'copper'), [bug(p, a, k) for p, a, k in (((.46, -.20, .34), 24, 1.5), ((-.44, -.16, .10), -30, 1.25), ((.40, -.26, -.28), 40, 1.1), ((-.30, -.10, .58), -12, 1.1))]]
@thing(view=(-20, 10), roll=-14, brush=.2, fin=False)
def flask_feather():
    b = liq([(.001, -.54), (.26, -.54), (.31, -.48), (.31, -.02), (.23, .16), (.10, .30), (.10, .44), (.135, .46), (.135, .50), (.001, .50)], '#ff9ad8', 28, .4, deep='#a85af0'); lb = [on(b.s, [(-.20, z), (0, z), (.20, z)], .012, '#fffaf0', .002) for z in (-.02, -.34)]; from_ = [gloss(q, .5) for q in (at(feather(1.05, .34, '#38c8ff', '#ffffff', .16, 9, .010), (-.16, .16, -.28), R(0, -34, 0) @ R(-90, 0, 0)), at(feather(.80, .28, '#ffe05a', '#ffffff', -.14, 9, .010), (.16, .18, -.26), R(0, 40, 0) @ R(-90, 0, 0)),)]
    fz = [gloss(glow(ball((x, y, z), r_, '#fff0fb', 9, 7), None, .35), .1) for x, y, z, r_ in ((0, 0, .58, .085), (.09, -.02, .60, .060), (-.09, -.01, .59, .062), (.03, -.02, .70, .060), (-.05, 0, .69, .048), (.13, 0, .72, .034), (-.14, 0, .76, .030), (.04, 0, .84, .038), (-.02, 0, .95, .024), (.14, 0, .90, .022))]; return [b, lb, from_, fz, bub([(.10, -.20, .06, .024), (-.12, -.19, -.10, .03), (.13, -.18, -.22, .026), (-.10, -.20, -.36, .022), (.02, -.22, .14, .02)])]
