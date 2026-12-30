"""The small things that make a square lived in: sleeping cats, a game of chess left standing, mugs and a loaf, crates of fruit and fish, tubs of flowers, snow folk, a lantern of snowballs.
python tools/zite/bl.py tools/zite/make/build_a/small.py [names] [out=folder]      The sizes are those of the game's stand-ins (Game Developer/tools/places/small.py), which these replace."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from props import staved, hoop, apple
SNOW, SHADE = '#f6f8ff', '#aebcf4'
def soft(s, low, z0, z1, k=.8): return dye(s, low, ss(z1, z0, s.p[:, 2]) * k)
# ---------------------------------------------------------------- cats
def head_(c, pale, inner, dark=None, eyes=('shut', 'shut'), ear2=None):
    """a cat's head at the nought, nose to -y"""
    f = Field(V(-.17, -.17, -.13), V(.17, .13, .13), .011); f.ell(V(0, 0, 0), V(.118, .102, .096)); [f.ell(V(x * .055, -.055, -.032), V(.058, .056, .046), .03) for x in (1, -1)]; h = blob(f, 300, c); dye(h, pale, ss(-.075, -.10, h.p[:, 1]) * ss(.0, -.03, h.p[:, 2]) * .95); L = [h]
    if dark: dye(h, dark, ss(.35, .7, np.sin(h.p[:, 0] * 95 + 1.57)) * ss(.03, .07, h.p[:, 2]) * ss(.06, .02, np.abs(h.p[:, 0])) * .9)
    for x in (1, -1):
        k = ear2 if (ear2 and x > 0) else c; e = horn([(x * .068, .012, .060), (x * .092, .018, .115), (x * .104, .020, .165)], .052, 5, k, 3, flat=.55, up=(0, 1, 0)); L += [e, horn([(x * .072, -.016, .072), (x * .092, -.010, .112), (x * .101, -.004, .146)], .030, 4, inner, 2, flat=.4, up=(0, 1, 0))]
        w = eyes[0 if x > 0 else 1]
        if w == 'shut': L.append(pipe([(x * .024, -.098, .012), (x * .034, -.101, .001), (x * .050, -.098, -.003), (x * .065, -.091, .001), (x * .075, -.082, .012)], .0058, 4, 5, '#3a2348'))
        else: L += [glow(ball((x * .049, -.088, .010), (.024, .016, .020), 'lime', 7, 5), 'lime', .25), ball((x * .050, -.103, .010), (.006, .006, .016), 'ink', 5, 3)]
        L += [pipe([(x * .035, -.10, -.030), (x * .115, -.105, -.022 - j * .022)], .0028, 3, 1, '#ffffff', ends=(None, None)) for j in (0, 1)]
    return L + [ball((0, -.117, -.014), (.015, .010, .011), '#ff8fa6', 5, 3)]
def curled(m, c, pale, low, dark=None, tip=None, patch=()):
    """asleep in a ring, its tail before its nose; m: 1 head to his left, -1 to the right"""
    f = Field(V(-.34, -.30, -.02), V(.34, .30, .34), .016); X = lambda x, y, z: V(x * m, y, z); f.ell(X(-.05, .05, .135), V(.225, .185, .135)); f.ell(X(.09, .07, .150), V(.135, .145, .125), .06); f.ell(X(-.15, -.05, .115), V(.125, .130, .115), .04); f.limb(X(.14, .02, .13), X(.17, -.10, .06), .085, .055, .04); f.ell(X(.09, -.19, .035), V(.062, .040, .034), .02); f.ell(X(.24, -.20, .032), V(.040, .052, .032), .02)
    b = blob(f, 860 if dark else 640, c); soft(b, low, .0, .12, .7); p = b.p
    if dark: a = np.arctan2(p[:, 1] - .03, p[:, 0] * m + .03); dye(b, dark, ss(.25, .55, np.sin(a * 6 + .6)) * ss(.09, .14, p[:, 2]) * ss(.05, .09, np.hypot(p[:, 0] * m + .03, p[:, 1] - .03)))
    for (x, y, z), r, k in patch: dye(b, k, ss(r, r * .82, np.linalg.norm(p - X(x, y, z), axis=1)))
    if tip: dye(b, pale, ss(-.13, -.17, p[:, 1]) * ss(.09, .06, p[:, 2]) * (p[:, 0] * m > .04))
    t = pipe([X(-.24, .10, .07), X(-.32, -.03, .05), X(-.26, -.20, .048), X(-.08, -.265, .046), X(.10, -.268, .046)], [.044, .050, .050, .046, .030], 7, 9, c)
    if dark: dye(t, dark, ss(.2, .6, np.sin(np.arctan2(t.p[:, 1], t.p[:, 0] * m) * 11)) * .85)
    dye(t, tip or c, ss(.01, .05, t.p[:, 0] * m)); return [b, t]
@make('cat_a')
def _(): return done(curled(1, '#ff9d42', '#fff1da', '#d9623a', '#d8602a', '#fff1da') + put(head_('#ff9d42', '#fff1da', '#ffb7a8', '#d8602a'), (.185, -.115, .150), (12, 8, 24)), reach=.14)
@make('cat_b')
def _():
    """the night cat: a loaf, one eye open"""
    c = '#3d3672'; f = Field(V(-.24, -.32, -.02), V(.24, .34, .36), .016); f.ell(V(0, .08, .140), V(.150, .215, .140)); f.ell(V(0, -.09, .165), V(.120, .120, .125), .06); [(f.ell(V(x * .100, .15, .10), V(.080, .120, .100), .04), f.ell(V(x * .055, -.205, .034), V(.044, .055, .034), .02)) for x in (1, -1)]; b = blob(f, 560, c); soft(b, '#2a2358', 0, .14, .8); dye(b, '#5a50a8', ss(.4, 1, b.normals()[:, 2]) * .7); dye(b, '#ffffff', ss(-.185, -.215, b.p[:, 1]) * ss(.085, .06, b.p[:, 2])); dye(b, '#ffffff', ss(.055, .03, np.abs(b.p[:, 0])) * ss(-.15, -.18, b.p[:, 1]) * ss(.09, .12, b.p[:, 2]))
    t = pipe([(.05, .27, .06), (.18, .24, .045), (.225, .06, .042), (.20, -.10, .042), (.15, -.20, .040)], [.042, .046, .046, .042, .026], 7, 8, c); dye(t, '#ffffff', ss(-.11, -.15, t.p[:, 1])); g = rng(4); S = []
    n = b.normals()
    for i in g.choice(np.flatnonzero((n[:, 2] > .55) & (b.p[:, 1] > -.05)), 7, False): S.append(glow(at(crisp(turn([(.011, 0), (0, .005)], 4, '#fff2b0'), 30), b.p[i] + n[i] * .001, aim(n[i])), '#fff2b0', .1))
    h = head_(c, '#ffffff', '#c98ad8', None, ('open', 'shut')); return done([b, t] + S + put(h, (0, -.165, .285), (4, 0, -8)), reach=.14)
@make('cat_c')
def _(): return done(curled(-1, '#fff6e6', '#ffffff', '#d8b8d8', None, '#6a4258', (((-.10, .10, .25), .125, '#ff9d42'), ((-.20, -.09, .20), .105, '#6a4258'), ((.12, .13, .24), .09, '#6a4258'))) + put(head_('#fff6e6', '#ffffff', '#ffb7a8', None, ear2='#ff9d42'), (-.185, -.115, .150), (12, -8, -24)), reach=.14)
# ---------------------------------------------------------------- chess
def man(kind, col, light):
    m = metal if False else (lambda s: s); T = lambda q, n=6: turn(q, n, col); foot_ = [(.027, 0), (.027, .008), (.013, .020)]
    if kind == 'p': return [T(foot_ + [(.010, .038), (.017, .050), (.010, .064), (0, .067)])]
    if kind == 'r': return [crisp(T(foot_ + [(.013, .055), (.022, .062), (.022, .084), (0, .080)]), 40)]
    if kind == 'b': return [T(foot_ + [(.011, .060), (.019, .078), (.006, .104), (0, .110)])]
    if kind == 'n': return [T(foot_ + [(.015, .034), (0, .036)]), pipe([(0, .006, .028), (0, .010, .066), (0, -.004, .084), (0, -.030, .070)], [.017, .016, .015, .008], 5, 5, col), horn([(0, .012, .080), (0, .016, .104)], .009, 4, col, 2)]
    top = glow(gem(.040, .013, 5, light, a=.1), light, .1) if kind == 'q' else glow(ball((0, 0, .020), .019, light, 7, 5), light, .1); return [T(foot_ + [(.012, .070), (.023, .088), (.016, .104), (0, .106)], 7), at(top, (0, 0, .104))]
@make('chess_table')
def _():
    """the sun plays against the moon"""
    F_ = crisp(turn([(.25, -.04), (.27, .02), (.24, .06), (.10, .11), (.062, .20), (.070, .32), (.115, .40), (.070, .48), (.062, .58), (.12, .67), (.27, .74), (.29, .765)], 10, '#c9793c'), 50); dye(F_, '#8a4a3a', ss(.14, -.02, F_.p[:, 2]) * .6); ring = metal(turn([(.118, .385), (.128, .400), (.118, .415)], 10, 'gold'), 'gold'); top = bx((.92, .92, .05), (0, 0, .785), '#b8683a'); edge = [metal(bx((.80, .016, .012), (0, y, .812), 'gold'), 'gold') for y in (.40, -.40)] + [metal(bx((.016, .80, .012), (x, 0, .812), 'gold'), 'gold') for x in (.40, -.40)]
    u = .094; P, F, K = [], [], []
    for i in range(8):
        for j in range(8): x, y = (i - 4) * u, (j - 4) * u; k = len(P); P += [(x, y, .8135), (x + u, y, .8135), (x + u, y + u, .8135), (x, y + u, .8135)]; F += [(k, k + 1, k + 2), (k, k + 2, k + 3)]; K += [C('#fff0cf' if (i + j) % 2 else '#7b56b8')] * 4
    sq = Skin(np.array(P), np.array(F)); sq.c = np.array(K); sq.n = np.tile(V(0, 0, 1.), (len(P), 1)); L = [F_, ring, top, sq] + edge; at_ = lambda kind, i, j, side: put(man(kind, *(('#ffe3a0', '#ffb52e') if side else ('#4b3a9c', '#7fe6ff'))), ((i - 3.5) * u, (j - 3.5) * u, .8135), (0, 0, 180 if side else 0), 1.12)
    for q in (('k', 6, 0, 1), ('r', 5, 0, 1), ('p', 5, 1, 1), ('p', 6, 1, 1), ('p', 7, 2, 1), ('b', 2, 3, 1), ('n', 5, 2, 1), ('p', 3, 3, 1), ('q', 3, 1, 1), ('p', 0, 1, 1), ('k', 6, 7, 0), ('r', 4, 7, 0), ('p', 5, 6, 0), ('p', 6, 5, 0), ('p', 7, 6, 0), ('q', 2, 5, 0), ('n', 4, 4, 0), ('p', 1, 5, 0), ('b', 6, 6, 0)): L += at_(*q)
    return done(L + put(man('p', '#4b3a9c', 0), (-.43, .16, .826), (0, 86, 30)) + put(man('p', '#ffe3a0', 0), (.432, -.10, .811)), reach=.10)
# ---------------------------------------------------------------- mugs and a loaf
def mug(col, p, a, drink='#a8602c', foam=False):
    s = turn([(.046, 0), (.054, .012), (.056, .060), (.052, .112), (.043, .112), (.043, .088), (0, .088)], 9, col); dye(s, drink, (s.p[:, 2] < .10) * (np.hypot(s.p[:, 0], s.p[:, 1]) < .044) * (s.p[:, 2] > .08)); dye(s, '#fff4dc', ss(.095, .11, s.p[:, 2]) * .55); L = [s, pipe([(.050, 0, .092), (.092, 0, .086), (.092, 0, .036), (.050, 0, .028)], .010, 5, 6, col)]
    if foam: L += [ball((0, 0, .108), (.050, .050, .020), '#fff8ea', 7, 4), ball((.022, -.026, .118), .021, '#ffffff', 6, 4)]
    return put(L, p, (0, 0, a))
@make('cups')
def _():
    a = np.linspace(0, TAU, 14, endpoint=False); o = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .6 * .20, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .6 * .115], 1); tray = at(crisp(slab(o, .022, .006, '#d99a56'), 40), (-.16, .02, .011), R(0, 0, 8) @ R(90, 0, 0)); loaf = ball((0, 0, 0), (.125, .070, .062), '#d9843a', 12, 8); loaf.p[:, 2] = np.maximum(loaf.p[:, 2], -.030); dye(loaf, '#f7b968', ss(.3, 1, loaf.normals()[:, 2]) * .6)
    cuts = [pipe([(x - .018, -.045, .040), (x, 0, .062), (x + .018, .045, .040)], [.007, .012, .007], 4, 4, '#ffe9bf') for x in (-.055, 0, .055)]; sl = at(crisp(turn([(.052, 0), (.054, .016), (0, .016)], 9, '#ffe9bf'), 40), (.115, -.050, .034), (12, 0, 0), (1, .8, 1)); dye(sl, '#c9742f', ss(.044, .050, np.hypot(sl.p[:, 0] - .115, (sl.p[:, 1] + .05) * 1.25)) * .9)
    cheese = at(crisp(slab(np.array([(0, 0), (.13, -.035), (.13, .035)]), .055, .004, '#ffd24a'), 40), (.045, -.040, .050), R(0, 0, 160) @ R(90, 0, 0)); return done([tray] + put([loaf] + cuts, (-.215, .045, .054), (0, 0, 14)) + [at(sl, (-.16, .02, 0)), at(cheese, (-.13, .03, 0))] + mug('#35c8c0', (.135, .075, 0), 20) + mug('#ff7a6a', (.205, -.115, 0), -35, foam=True) + mug('#8a6ae0', (-.02, -.185, 0), 215, '#7a3a5a'), reach=.10)
# ---------------------------------------------------------------- crates to choose from
def tray_(col='#dca260', seed=0, w=.86, d=.60, h=.34):
    g = rng(seed); L = [bx((w * .94, d * .92, .03), (0, 0, .02), dusky(C(col), .8))]
    for y in (d / 2 - .014, -d / 2 + .014): L += [bx((w, .028, .088), (0, y, .055 + i * .112), tone(C(col), g.uniform(.90, 1.10), 1, g.uniform(-6, 6)), (0, g.uniform(-.8, .8), 0)) for i in range(3)]
    for x in (w / 2 - .014, -w / 2 + .014): L += [bx((.028, d - .05, .088), (x, 0, .055 + i * .112), tone(C(col), g.uniform(.84, 1.04), 1, g.uniform(-6, 6))) for i in ((0, 1) if x else ())] + [pipe([(x * 1.02, -.12, .30), (x * 1.07, 0, .255), (x * 1.02, .12, .30)], .013, 5, 8, 'rope'), bx((.028, d - .05, .030), (x, 0, .322), tone(C(col), .98))]
    return L + [bx((.045, .045, h + .02), (x * (w / 2 - .045), y * (d / 2 - .045), h / 2 + .01), HONEY) for x in (1, -1) for y in (1, -1)]
def lie(n, m, w, d, z, seed, up=.035): g = rng(seed); return [((i - (n - 1) / 2) * w / n + (.25 if j % 2 else -.25) * w / n + g.uniform(-.012, .012), (j - (m - 1) / 2) * d / m + g.uniform(-.012, .012), z + up * math.cos((i - (n - 1) / 2) / n * 3) + g.uniform(-.012, .012)) for j in range(m) for i in range(n)]
def fill(col, z, w=.79, d=.53): return bx((w, d, z - .04), (0, 0, (z + .04) / 2), col)
@make('fruit_crate_a')
def _():
    """apples, polished one by one; one has been tasted"""
    L = tray_(seed=1) + [fill('#8a2f3c', .255)]; K = ('#ff3f4a', '#ff6a3a', '#ffc53a', '#ff3f4a', '#a8dc3c')
    for i, p in enumerate(lie(5, 3, .78, .52, .285, 2) + [(-.20, .04, .385), (.04, -.05, .392), (.21, .07, .380)]):
        q = apple(p, .078, K[(i * 3 + i // 4) % 5], i); s = q[0]; dye(s, '#fff0b0', ss(.45, .95, unit(s.p - np.asarray(p)) @ unit(V(.3, -.4, .8))) * .55); L += q
        if i % 4 == 1: L.append(at(leaf(.085, .045, '#3fae4a', .3, .3, 2, 'lime', .45, 0), np.asarray(p) + V(0, 0, .085), aim_flat(i * 77, 24)))
    return done(L, reach=.14)
@make('fruit_crate_b')
def _():
    """pumpkins and cabbages"""
    def pumpkin(p, r, col, a): s = turn([(r * .30, -r * .62), (r * .82, -r * .48), (r, 0), (r * .80, r * .46), (r * .26, r * .56), (0, r * .44)], 14, col, bump=lambda A, z: -.09 * np.abs(np.sin(A * 3.5))); dye(s, '#ffce5a', ss(.3, 1, s.normals()[:, 2]) * .4); return put([s, pipe([(0, 0, r * .40), (0, .01, r * .78), (r * .16, .02, r * .98)], [r * .17, r * .10, r * .12], 5, 3, '#5f9a3a')], p, (6, 4, a))
    cab = lambda p, r: [ball(p, r * .82, '#b9ea7a', 8, 6)] + [at(leaf(r * 1.5, r * 1.5, '#5fcf62', -.62, .30, 3, '#d8f79a', .55, .1), np.asarray(p) - [0, 0, r * .66], aim_flat(a, 30 + (a % 7) * 3)) for a in range(0, 360, 60)]
    return done(tray_('#d0935a', 2) + [fill('#c9a04a', .235)] + pumpkin((-.255, -.10, .335), .150, '#ff8f2a', 0) + pumpkin((-.185, .145, .318), .118, '#ffb52e', 40) + pumpkin((.02, .02, .325), .125, '#ff7a3a', 90) + cab((.265, -.095, .315), .125) + cab((.225, .140, .315), .112) + pumpkin((.03, -.195, .290), .072, '#fff0c0', 20) + pumpkin((.055, .205, .292), .075, '#ffb52e', 70), reach=.14)
@make('fruit_crate_c')
def _():
    """fish on ice"""
    def fish(c, k, p, a, r=8):
        b = ball((0, 0, 0), (.155, .040, .058), c, 10, 7); b.p[:, 1:] *= (1 - .45 * ss(.02, .15, b.p[:, 0]))[:, None]; dye(b, '#fff6ea', ss(-.018, -.046, b.p[:, 2]) * .9); dye(b, tone(C(c), .72, 1.2), ss(.022, .048, b.p[:, 2]) * .8); L = [b] + [ball((-.110, s * .024, .010), .012, '#ffffff', 5, 3) for s in (1, -1)] + [ball((-.114, s * .032, .010), .0065, 'ink', 4, 3) for s in (1, -1)] + [at(crisp(slab(np.array([(.125, 0), (.215, .058), (.190, 0), (.215, -.058)]), .010, .002, tone(C(c), .85, 1.2)), 40), (0, 0, 0), (90, 0, 0)), at(crisp(slab(np.array([(-.03, .044), (.05, .090), (.07, .036)]), .008, .002, tone(C(c), .85, 1.2)), 40), (0, 0, 0), (90, 0, 0))]
        return put(L, p, (90 - r, 0, a), k)
    g = rng(5); L = tray_('#c98a68', 3) + [fill('#bfe9ff', .255)]
    for i, p in enumerate(lie(7, 4, .76, .50, .262, 4, .012)): s = at(crisp(bx((.085, .085, .070), (0, 0, 0), ('#dff6ff', '#a9e2ff', '#ffffff')[i % 3]), 30), p, (g.uniform(-28, 28), g.uniform(-28, 28), g.uniform(0, 90)), g.uniform(.8, 1.15)); s.a[:] = .72; L.append(s)
    return done(L + fish('#ff8a6a', 1.05, (-.17, .10, .335), 14) + fish('#4fb8e8', 1.0, (.13, .125, .335), -12) + fish('#35c8b0', 1.1, (-.03, -.045, .345), 6, 14) + fish('#4fb8e8', .92, (-.20, -.165, .330), -8) + fish('#ff9ac0', .95, (.19, -.160, .335), 172, -8), reach=.14)
# ---------------------------------------------------------------- tubs
def tub(wood, iron, seed): return [staved([(.355, -.05), (.405, .16), (.440, .44), (.405, .44), (.385, .37)], 11, wood, seed), hoop(.383, .08, .055, .016, iron), hoop(.424, .33, .055, .016, iron), ball((0, 0, .375), (.39, .39, .045), '#6a4038', 10, 4)]
def mounds(cols, seed, green=('leafdark', 'leaf', 'leaf2'), n=8, lv=13):
    g = rng(seed); L = posy(.46, .46, .40, cols, n, seed, green, r=.066, lv=lv, m=1, sway=.3, spill=.1, lf=.85); L = put(L, (0, 0, .46))
    for i in range(5): a = i * TAU / 5 + g.uniform(-.2, .2); L += put(posy(.42, .42, .32, cols, n, seed + i + 1, green, r=.066, lv=lv, m=1, sway=.3, spill=.45, lf=.85), (math.cos(a) * .245, math.sin(a) * .245, .37), (0, 0, g.uniform(0, 360)), g.uniform(.9, 1.1))
    return L
def tall(kind, cols, n, h, seed, a=1.0, r=.115):
    g = rng(seed); o = []
    for i in range(n): b = i * 360 / n + g.uniform(-14, 14); k = h * g.uniform(.86, 1.1); hd = petals(kind, r, r * .62, cols[i % len(cols)], 30, '#ffe27a', None, .30, 1, seed=i, a=a); o.append(at(flower(k, hd, .20, 26, 0, '#2f8f57', .010, 0, i), (math.cos(math.radians(b - 90)) * .12, math.sin(math.radians(b - 90)) * .12, .38), (0, 0, b)))
    return o
@make('flower_tub_a')
def _(): return done(tub('#d9945a', 'gold', 1) + mounds(('#ff9a2e', '#ffd23a', '#fff4dc'), 3) + tall(7, ('#ffc42e', '#ff7a3a', '#ffe27a'), 6, .50, 2), reach=.18)
@make('flower_tub_b')
def _(): return done(tub('#c98468', 'gold', 2) + mounds(('#ff8fc0', '#ffffff', '#ffc4dc'), 5) + tall(6, ('#ff5f9e', '#fff0f6', '#ff8fc0'), 6, .50, 6), reach=.18)
@make('flower_tub_c')
def _(): return done(tub('#7f63a8', 'silver', 3) + mounds(('#8ff0ff', '#b9a0ff', '#e6dcff'), 7, green=('#1f6a72', '#2f9a8a', '#6fd8b8')) + tall(6, ('#6fe6ff', '#b08aff'), 6, .50, 8, a=.45), reach=.18)
# ---------------------------------------------------------------- snow
def snowball(p, r, seed, n=12, m=8): s = ball(p, (r, r, r * .94), SNOW, n, m, .05, seed); dye(s, SHADE, ss(.25, -.75, s.normals()[:, 2]) * .85); return s
def face(H, r, nose=.30, smile=True):
    L = [horn([H + V(0, -r * .90, -.01), H + V(.01, -r * .9 - nose * .6, -.005), H + V(.03, -r * .9 - nose, .015)], .042 * r / .25, 6, '#ff8a2e', 4)]; on_ = lambda a, b: H + V(math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)) * r * .985; L += [ball(on_(x * .36, .30), .030 * r / .25, 'ink', 6, 4) for x in (1, -1)]; return L + [ball(on_(x, -.42 + .16 * (abs(x) / .5) ** 2), .015 * r / .25, 'ink', 5, 3) for x in np.linspace(-.5, .5, 5)] * smile
def scarf(z, r, t, col, col2, a=20, L_=.42):
    s = pipe([(math.cos(q) * r, math.sin(q) * r, z + .02 * math.sin(q * 2)) for q in np.linspace(0, TAU, 13)], t, 6, 14, col, .75); o = [s]
    for k, d in ((0, L_), (1, L_ * .72)): e = board([(0, -r - t * .5, z), (.03 + k * .06, -r - t * 1.6, z - d * .5), (.05 + k * .12, -r - t * 1.3, z - d)], t * 2.0, .028, col, (0, -1, 0), 5, k, .05, True); dye(e, col2, ss(z - d * .62, z - d * .72, e.p[:, 2])); o += put([e], (0, 0, 0), (0, 0, a + k * 14))
    return o
def twig(P, r, seed): g = rng(seed); P = [np.asarray(q, float) for q in P]; e, d = P[-1], unit(P[-1] - P[-2]); return [pipe(P, [r, r * .8, r * .6], 5, 4, '#7a4a3c')] + [horn([e - d * .04, e + (d + V(0, g.uniform(-.3, .3), k)) * .10], r * .6, 4, '#7a4a3c', 2) for k in (.9, -.5, .15)]
@make('snowman_a')
def _():
    H = V(.02, -.02, 1.50); hat = [crisp(turn([(.33, 0), (.345, .018), (.33, .035), (.205, .040), (.195, .20), (.225, .38), (.19, .405), (0, .395)], 14, '#5a3fb8'), 40), turn([(.212, .045), (.218, .070), (.208, .110), (.198, .11)], 14, '#ff6a7a'), glow(at(crisp(gem(.055, .045, 4, '#ffe27a', a=.1), 30), (0, -.215, .055), (0, 0, 45)), '#ffe27a', .12)]
    L = [snowball((0, 0, .40), .50, 1, 14, 9), snowball((0, 0, 1.02), .355, 2, 13, 8), snowball(H, .255, 3, 12, 8)] + face(H, .255) + put(hat, H + V(-.01, .02, .185), (-8, -9, 0)) + scarf(1.285, .225, .070, '#ff5f6a', '#ffd23a') + twig([(.28, 0, 1.12), (.56, -.04, 1.22), (.78, -.10, 1.46)], .024, 1) + twig([(-.28, 0, 1.12), (-.55, -.06, 1.10), (-.76, -.14, 1.30)], .024, 2)
    L += [glow(ball((0, -.355 * math.cos(b) - .002, 1.02 + .355 * .94 * math.sin(b)), (.030, .022, .030), '#4fd8ff', 6, 4), '#4fd8ff', .35) for b in (.38, .02, -.36)]; L += put(bird('#5fb8ff', '#ff8a6a', .62), (.60, -.05, 1.262), (0, 0, 25)); return done(L, reach=.2)
@make('snowman_b')
def _():
    """the small one, both arms up"""
    H = V(0, -.02, .86); cap = [turn([(.205, -.02), (.222, .02), (.205, .065)], 12, '#fff6ea'), pipe([(0, 0, .04), (0, .02, .15), (.03, .07, .27), (.10, .10, .32)], [.196, .155, .075, .030], 10, 7, '#2fc0b0'), ball((.13, .11, .315), .055, '#fff6ea', 7, 5, .08)]; dye(cap[1], '#ffd23a', ss(.3, .7, np.sin(cap[1].p[:, 2] * 52)))
    return done([snowball((0, 0, .29), .345, 4, 13, 8), snowball(H - V(0, 0, .04), .225, 5, 12, 8)] + face(H - V(0, 0, .04), .225, .17) + put(cap, H + V(0, .015, .085), (-10, 8, 0)) + scarf(.605, .175, .058, '#b06ae8', '#ffd0ec', -25, .30) + twig([(.18, 0, .52), (.34, -.03, .66), (.44, -.05, .90)], .017, 3) + twig([(-.18, 0, .52), (-.34, -.03, .66), (-.42, -.05, .92)], .017, 4) + [ball((0, -.345 * math.cos(b), .29 + .32 * math.sin(b)), (.024, .018, .024), '#ff6a7a', 6, 4) for b in (.42, .05)], reach=.18)
@make('snow_lantern')
def _():
    """a lantern as children build it: snowballs in a ring, ring on ring, and a candle within"""
    L = []; g = rng(3)
    for n, r, z, k, o in ((8, .300, .080, .112, 0), (7, .262, .232, .104, .5), (6, .205, .372, .094, .15), (5, .150, .492, .078, .6)):
        for i in range(n):
            a = (i + o) / n * TAU + g.uniform(-.05, .05); p = V(math.cos(a) * r, math.sin(a) * r, z); s = ball(p, k * g.uniform(.94, 1.06), SNOW, 8, 6, .05, i + n * 9); N = s.normals(); inw = -(N[:, 0] * math.cos(a) + N[:, 1] * math.sin(a)); side = np.abs(-N[:, 0] * math.sin(a) + N[:, 1] * math.cos(a)); q = np.clip(ss(-.25, .35, inw) + ss(.55, .95, side) * .65 * ss(-.75, -.2, inw), 0, 1)
            s.c[:] = C('#fff3e0'); dye(s, '#ffd9b0', ss(.3, -.9, N[:, 2]) * .8); dye(s, '#ffa632', q); s.a = .52 - .37 * q; L.append(s)      # snow lets the light through: by night the outer side would else be dark as a blackberry
    heart = glow(ball((0, 0, .26), (.20, .20, .25), '#ffb43a', 9, 7), '#ffb43a', .0); fl = [at(q, (0, 0, .46), (0, 0, 0), 1) for q in flat(flame(.21, .062))]; return done(L + [heart] + fl + [ball((0, 0, -.045), (.41, .41, .065), SNOW, 12, 4, .05, 5)], reach=.0)
if __name__ == '__main__': run('props')
