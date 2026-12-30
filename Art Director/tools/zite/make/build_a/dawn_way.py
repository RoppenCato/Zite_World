"""The way up the Dawn Stair (Robin's additions, 6): steps, rail, bowls of light, shrines, the gate at the foot, the floor of the top. The crystals are in make/nature/dawn_stair.py.
python tools/zite/bl.py tools/zite/make/build_a/dawn_way.py [names] [out=folder]      The sizes are those of the game's stand-ins (tools/places/dawn.py), which these replace.
One thought for all of it: the sun that comes up. Pale stone, lapis for the night, coral and gold for the morning. The higher one gets the more gold."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
SAND, PALE, DEEP, LAPIS, SKY, CORAL_, GOLDC, JOINT = '#e8be86', '#f5dcb0', '#c98a62', '#2f55c4', '#5a8af0', '#ff8468', '#ffc23e', '#a4684e'
FIRE_, FROST_, THUNDER_ = '#ff6a32', '#4ab4ff', '#9a5cff'
def st(size, p, col=PALE, seed=0, r=(0, 0, 0), bev=.035, wob=.012, top=1.0, cuts=(2, 1, 1)):
    """a hewn block, its edges worn, darker and warmer below"""
    b = box(size, bev, tone(C(col), rng(seed).uniform(.95, 1.05), 1, rng(seed).uniform(-5, 5)), cuts, top=top); b = crisp(wobble(b, wob, 2.2, seed), 34); dye(b, DEEP, ss(-size[2] * .1, -size[2] * .5, b.p[:, 2]) * .45); return at(b, p, r)
def gold(s, a=40): return metal(crisp(s, a) if a else s, 'gold')
def gilt(s, a=40):
    """gold that looks at one from the front or lies flat: painted, for the mirror in `metal` shows it the dark side"""
    s = crisp(s, a) if a else s; s.n is None and s.normals(); s.paint(C(GOLDC)); dye(s, '#fff0a0', ss(.3, .9, s.n[:, 2]) * .6); return dye(s, '#d9782e', ss(.1, -.7, s.n[:, 2]) * .8)
def sun(r, p, n=12, rays=(1.42, 1.22), light=.55, face=True, half=False):
    """a sun of gold that faces -y: a ring, a heart that shines a little, rays apart from it"""
    A = np.linspace(0, TAU, 25); L = [gilt(at(turn([(r, 0), (r * .97, .045), (r * .86, .035), (r * .80, 0)], 22, 'gold'), (0, 0, 0), (90, 0, 0)), 0)]; h = at(turn([(r * .82, .004), (r * .60, .030), (0, .050)], 18, '#ffd860'), (0, 0, 0), (90, 0, 0)); dye(h, '#ff9a4a', ss(r * .45, r * .82, np.hypot(h.p[:, 0], h.p[:, 2])) * .7); L.append(glow(h, None, light))
    for i in range(n):
        a = i / n * TAU + math.pi / 2; k = rays[i % 2]
        if half and math.sin(a) < -.1: continue
        w = r * .105; q = slab(np.array([(-w, r * 1.09), (w, r * 1.09), (w * .15, r * k), (-w * .15, r * k)]), .04, .010, 'gold'); L.append(gilt(at(q, (0, -.02, 0), (0, 90 - math.degrees(a), 0))))
    return put(L, p)
def grass(P, h=.2, seed=0, n=5): return tufts(P, n, h, .022, ('#b88a3a', '#f0d078'), .7, seed, .07, 2, .3)
# ---------------------------------------------------------------- the steps: tops at nought, 3.6 wide, .72 deep; many of them, so few triangles
def tile(x, w, col, y=-.366, z=-.10, h=.075): return bx((w, .016, h), (x, y, z), col)
@make('dawn_step_a')
def _():
    """whole: a band of lapis under its lip and a small sun in the middle"""
    L = [st((3.6, .72, .44), (0, 0, -.22), PALE, 1, cuts=(4, 1, 1))]; dye(L[0], SAND, ss(.10, .30, L[0].p[:, 1]) * .5); L += [tile(x + sg * .30, .145, LAPIS if i % 2 else SKY) for sg in (1, -1) for i, x in enumerate(np.arange(5) * .165 * sg)]; d = turn([(.115, 0), (.10, .022), (0, .030)], 12, 'gold'); L.append(gilt(at(d, (0, -.362, -.10), (90, 0, 0)))); return done(L, reach=.2)
@make('dawn_step_b')
def _():
    """of two stones, grass in the joint"""
    L = [st((1.86, .72, .44), (-.87, 0, -.22), PALE, 2, (0, 0, .6)), st((1.68, .70, .44), (.95, .012, -.235), SAND, 3, (0, .6, -1.0))] + [tile(-.87 + (i - 1.5) * .165, .145, (CORAL_, GOLDC)[i % 2]) for i in range(4)] + [grass([(.08, -.30, -.10), (.09, -.10, -.06)], .17, 3, 4)]; return done(L, reach=.2)
@make('dawn_step_c')
def _():
    """broken, sand in it, somebody has laid a flat stone in its place"""
    L = [st((1.54, .72, .44), (-1.02, 0, -.22), SAND, 4, (0, 0, -.8)), st((1.20, .64, .40), (.42, -.03, -.232), PALE, 5, (0, -.8, 5), .06, .025), st((.62, .52, .36), (1.42, .06, -.23), SAND, 6, (2, 2, -14), .07, .03)]; s = ball((1.02, .10, -.10), (.34, .30, .11), '#f2cd8c', 10, 5); L += [s, ball((-.22, .16, -.09), (.22, .20, .095), '#f2cd8c', 8, 5), grass([(1.10, -.12, -.03), (-.24, .02, -.03)], .20, 5, 5)]; return done(L, reach=.2)
# ---------------------------------------------------------------- the rail: 3 m along y, joins end to end
@make('dawn_rail')
def _():
    L = []
    for s in (-1, 1): y = s * 1.5; L += [st((.36, .36, 1.10), (0, y, -.36), SAND, 10 + s, bev=.05, cuts=(1, 1, 1)), st((.25, .25, .74), (0, y, .52), PALE, 13 + s, bev=.04, wob=.006, top=.84, cuts=(1, 1, 2)), st((.33, .33, .09), (0, y, .915), LAPIS, 16 + s, bev=.028, wob=0, cuts=(1, 1, 1))] + [gold(at(turn([(.0, 0), (.13, .02), (.155, .06), (.10, .13), (.03, .17), (.0, .20)], 9, 'gold'), (0, y, .955)))] + [gilt(at(turn([(.062, 0), (.05, .016), (0, .02)], 8, 'gold'), (x * .118, y, .74), (0, 90 * x, 0))) for x in (1, -1)]
    for z, h, c in ((.80, .17, CORAL_), (.45, .13, '#ffb45a')):
        P = [(0, y, z - h * (1 - (y / 1.42) ** 2)) for y in np.linspace(-1.42, 1.42, 9)]; r_ = pipe(P, .034, 6, 24, c, bump=lambda t, a: .16 * np.sin(a * 2 + t * 90)); dye(r_, tone(C(c), .72), (np.sin(np.arange(len(r_.p)) * 1.3) > .5) * .35); L.append(r_)
    for y, c in ((-.45, FIRE_), (.05, GOLDC), (.52, THUNDER_)):      # ribbons tied by those who came up
        z = .80 - .17 * (1 - (y / 1.42) ** 2); N = np.array([[V(.02 * math.sin(v * 5 + y * 9), y + u * .035 + .03 * math.sin(v * 4 + y), z - .02 - v * (.30 + .1 * abs(y))) for v in np.linspace(0, 1, 5)] for u in (-1, 1)]); L += [cloth(N, c, .008), ball((0, y, z), (.048, .045, .045), c, 6, 4)]
    return done(L, reach=.2)
# ---------------------------------------------------------------- the bowl of light
@make('dawn_lamp')
def _():
    """a pillar that opens like the great crystal: leaves of gold round a splinter of light"""
    L = [st((.60, .60, 1.02), (0, 0, -.29), SAND, 20, bev=.06, cuts=(1, 1, 1)), st((.44, .44, .09), (0, 0, .255), LAPIS, 21, bev=.03, wob=0, cuts=(1, 1, 1))]; p = turn([(.17, .29), (.135, .40), (.12, .72), (.135, 1.0), (.17, 1.07), (.0, 1.08)], 12, PALE, bump=lambda A, z: -.05 * (np.sin(A * 6) > .3)); L += [p, gold(turn([(.135, .60), (.155, .62), (.155, .67), (.135, .69)], 12, 'gold'))]
    for i in range(8):
        a = i / 8 * TAU; k = 1 if i % 2 == 0 else .82; N = np.array([[(lambda r, z, w: V(math.cos(a) * r - math.sin(a) * w * u, math.sin(a) * r + math.cos(a) * w * u, z + .02 * abs(u)))(*q) for q in ((.10, 1.05, .05), (.24, 1.10, .10), (.35 * k, 1.24, .115), (.39 * k, 1.38 * (.5 + .5 * k), .06), (.41 * k, 1.47 * (.5 + .5 * k), .004))] for u in (-1, 0, 1)]); L.append(metal(cloth(N, 'gold', .016), 'gold') if i % 2 == 0 else cloth(N, CORAL_, .016))
    for x, y, r, h, a in ((0, 0, .105, .60, 0), (.11, .04, .065, .34, 16), (-.09, .08, .06, .30, -18), (.01, -.11, .055, .26, 0)): g = gem(h, r, 6, '#ffb45a', .5, .6, (0, 0), int(h * 90), .3, .35, 0); dye(g, '#fff2c4', ss(h * .35, h, g.p[:, 2]) * .9); L.append(glow(at(g, (x, y, 1.18), (-y * 160, a, 0)), None, .28))
    return done(L, reach=.2)
# ---------------------------------------------------------------- the shrine
@make('dawn_shrine')
def _():
    """where one gets one's breath: the sun in a blue niche over a bowl of water, a seat on each side, a jug, a cushion somebody left"""
    L = [st((4.4, 1.5, 1.24), (0, .35, -.58), SAND, 30, bev=.07, cuts=(5, 2, 1)), st((4.1, 1.30, .07), (0, .35, .055), PALE, 31, bev=.02, wob=.006, cuts=(4, 1, 1))]
    # the wall with its niche: two piers, an arch of wedges, the blue behind
    for s in (1, -1): L += [st((.52, .62, 1.02), (s * .83, .66, .59), PALE, 33 + s, bev=.045, cuts=(1, 1, 2)), st((.50, .60, .84), (s * .82, .66, 1.52), PALE, 36 + s, bev=.045, cuts=(1, 1, 2)), st((.62, .72, .13), (s * .83, .65, .15), LAPIS, 38, bev=.03, wob=0), gold(at(box((.56, .66, .06), .015, 'gold'), (s * .82, .65, 1.965)))]
    for i, a in enumerate(np.radians(np.linspace(12, 168, 7))): L.append(st((.40, .60, .46), (math.cos(a) * .80, .66, 2.02 + math.sin(a) * .74), (PALE, SAND)[i % 2], 40 + i, (0, 90 - math.degrees(a), 0), .04, .01, 1.14, (1, 1, 1)))
    L += [st((.44, .54, 1.02), (s * .99, .70, 2.46), SAND, 48 + s, bev=.04, cuts=(1, 1, 2)) for s in (1, -1)] + [st((1.60, .22, 2.9), (0, .90, 1.45), DEEP, 47, bev=.03, wob=0)]
    X, Z = np.meshgrid(np.linspace(-.60, .60, 9), np.linspace(.09, 2.62, 13), indexing='ij'); k = np.stack([X, np.full_like(X, .76), Z], -1); n = cloth(k, LAPIS, .02); z = n.p[:, 2]; n.c = np.array(['#5a2f9a']) if 0 else n.c; dye(n, '#ff9a6a', ss(1.15, .1, z) * .95); dye(n, '#e85a9a', np.exp(-((z - 1.05) / .33) ** 2) * .75); dye(n, '#27308a', ss(1.7, 2.6, z)); L.append(n); g = rng(4)
    for i in range(13): x, z_ = g.uniform(-.50, .50), g.uniform(1.95, 2.50); L.append(gold(at(turn([(.022 + .014 * (i % 3 == 0), 0), (0, .012)], 5, 'gold'), (x, .745, z_), (90, 0, i * 20)), 0))
    L += sun(.34, (0, .72, 1.52), 12, (1.52, 1.28), .42)
    # hills at the foot of the picture, cut of stone
    for j, (c, y, zz, f) in enumerate((('#8a4a9a', .735, .74, 1.0), ('#5a3a8a', .715, .54, 2.2))): o = [(x, zz + .09 * math.sin(x * 5 * f + j) + .05 * math.sin(x * 11 + j)) for x in np.linspace(.57, -.57, 13)] + [(-.57, .09), (.57, .09)]; L.append(at(slab(np.array(o)[::-1], .03, .008, c), (0, y, 0)))
    # cornice: lapis, gold, and a half sun on top
    L += [st((2.55, .84, .16), (0, .62, 3.02), PALE, 50, bev=.04, wob=.006), st((2.35, .76, .11), (0, .62, 3.15), LAPIS, 51, bev=.03, wob=0), gold(at(box((2.05, .66, .08), .02, 'gold'), (0, .62, 3.24)))] + put(sun(.30, (0, 0, 0), 12, (1.55, 1.30), .55, half=True), (0, .52, 3.27)) + [st((1.0, .5, .12), (0, .66, 3.31), PALE, 52, bev=.03, wob=0)]
    # the bowl of water
    L += [at(turn([(.26, .0), (.24, .06), (.13, .16), (.115, .34), (.15, .46), (.30, .52), (.44, .62), (.47, .72), (.44, .75), (.39, .70), (.0, .66)], 18, PALE, bump=lambda A, z: .03 * np.abs(np.sin(A * 6)) * ss(.45, .6, z)), (0, -.06, .09)), gilt(pipe([(math.cos(a) * .462, math.sin(a) * .462 - .06, .84) for a in np.linspace(0, TAU, 25)], .030, 6, 24, 'gold'), 0), glow(at(turn([(.41, .0), (.22, .008), (0, .004)], 18, '#5ad8e8'), (0, -.06, .795)), None, .6)] + [pipe([(math.cos(a) * r + .03, math.sin(a) * r - .08, .806) for a in np.linspace(0, TAU, 13)], .006, 3, 12, '#e8ffff') for r in (.12, .23)]
    for s in (1, -1): L += [st((.34, .50, .40), (s * (1.66 + q * .30), .36, .27), SAND, 55 + s * 2 + q, bev=.04) for q in (-1, 1)] + [st((1.04, .66, .10), (s * 1.66, .34, .52), LAPIS, 58 + s, bev=.03, wob=.004), gold(at(box((1.0, .02, .03), .006, 'gold'), (s * 1.66, .008, .52)))]
    c = box((.52, .46, .15), .07, CORAL_, (3, 3, 1), at_=(0, 0, 0), belly=.10); L += put([c] + [ball((x * .25, y * .22, -.01), .035, GOLDC, 6, 4) for x in (1, -1) for y in (1, -1)], (-1.62, .30, .645), (3, -4, 12)); L += put([turn([(.0, 0), (.09, 0), (.16, .12), (.15, .22), (.07, .32), (.065, .38), (.10, .42), (.075, .42), (.0, .36)], 14, '#e0714a'), pipe([(.07, 0, .38), (.17, 0, .37), (.20, 0, .26), (.145, 0, .17)], .018, 6, 10, '#e0714a'), turn([(.158, .125), (.166, .15), (.160, .18)], 14, '#fff0d0')], (1.96, .42, .575), (0, 0, 40)); L.append(grass([(-2.10, -.30, .02), (2.12, -.28, .02), (-1.12, .02, .06)], .26, 8, 6))
    return done(L, reach=.35)
# ---------------------------------------------------------------- the gate
@make('dawn_gate')
def _():
    """at the foot: two slender stones that lean a little to one another, between their tips the sun comes up"""
    L = []
    for s in (1, -1):
        X = lambda z: s * (3.1 - .030 * z); L += [st((1.62, 1.62, 1.9), (s * 3.12, 0, -.46), SAND, 60 + s, bev=.10, cuts=(2, 2, 1)), st((1.36, 1.36, .20), (s * 3.11, 0, .56), PALE, 62 + s, bev=.05, wob=.01)]
        z = .66
        for i, (h, w) in enumerate(((1.35, 1.12), (.95, 1.04), (1.25, .98), (.85, .90), (1.05, .84))):
            c = (PALE, SAND)[i % 2]; L.append(st((w, w, h), (X(z + h / 2), 0, z + h / 2), c, 64 + i * 2 + s, (0, -s * 1.7, (i % 2 - .5) * 2.4), .05, .016, .955, (1, 1, 2))); z += h
            if i < 4: L.append(st((w * .99, w * .99, .10), (X(z + .04), 0, z + .045), (LAPIS, CORAL_, LAPIS, GOLDC)[i], 80 + i, (0, -s * 1.7, 0), .025, 0, cuts=(1, 1, 1))) if i != 3 else L.append(gold(at(box((.86, .86, .10), .025, 'gold'), (X(z + .04), 0, z + .045), (0, -s * 1.7, 0)))); z += .09
        L.append(gold(at(turn([(.62, 0), (.60, .08), (.02, .95), (0, .95)], 4, 'gold'), (X(z), 0, z - .01), R(0, -s * 1.7, 0) @ R(0, 0, 45)), 30))
        # what the way asks, one on each stone, front and back: flame, snowflake (left), bolt, star (right)
        for d in (1, -1):
            f = lambda P, zz: put([pipe([(x, 0, y) for x, y in q], .030, 5, len(q) * 2, c_, flat=.6, up=(0, 1, 0)) for q, c_ in P], (X(zz), -d * (.585 if zz < 2 else .505), zz), (0, 0, 0 if d > 0 else 180)); k = .30
            fl = [([(-.5 * k, -.5 * k), (-.62 * k, 0), (-.3 * k, .3 * k), (-.25 * k, .8 * k), (.1 * k, .4 * k), (.22 * k, 1.05 * k), (.6 * k, .3 * k), (.58 * k, -.2 * k), (.3 * k, -.55 * k), (-.2 * k, -.65 * k), (-.5 * k, -.5 * k)], FIRE_)]; sn = [([(math.sin(a) * t * k * .9, math.cos(a) * t * k * .9) for t in (-1, 1)], FROST_) for a in np.radians((0, 60, 120))] + [([(math.sin(a) * .5 * k + math.sin(a + q) * .3 * k, math.cos(a) * .5 * k + math.cos(a + q) * .3 * k), (math.sin(a) * .5 * k, math.cos(a) * .5 * k)], FROST_) for a in np.radians(range(0, 360, 60)) for q in (.9, -.9)]; bo = [([(.3 * k, 1.0 * k), (-.42 * k, .02 * k), (.10 * k, .06 * k), (-.28 * k, -.95 * k), (.46 * k, .20 * k), (0, .18 * k), (.3 * k, 1.0 * k)], THUNDER_)]
            L += [q for q in f(fl if s > 0 else bo, 3.62)] + [q for q in f(sn, 1.42) if s > 0]
            if s < 0: L += put(sun(.17, (0, 0, 0), 8, (1.7, 1.45), .75), (X(1.42), -d * .59, 1.42), (0, 0, 0 if d > 0 else 180))
    # the bow and the sun on it
    P = [(3.02 * math.cos(t), 0, 5.92 + 1.02 * math.sin(t)) for t in np.linspace(0, math.pi, 17)]; b = pipe(P, [.20] * 17, 8, 26, 'gold'); L += [gold(b, 0)] + [gold(at(turn([(.20, -.05), (.27, -.03), (.27, .03), (.20, .05)], 10, 'gold'), P[i], (0, 90 - 180 * i / 16 + 90, 0)), 0) for i in (3, 6, 10, 13)]
    c = V(0, 0, 7.02); L += put(sun(.92, (0, 0, 0), 16, (1.62, 1.34), .42, half=True), c + V(0, -.10, 0)) + put(sun(.92, (0, 0, 0), 16, (1.62, 1.34), .42, half=True), c + V(0, .10, 0), (0, 0, 180)) + [gilt(at(turn([(.93, -.11), (.97, 0), (.93, .11)], 24, 'gold'), c, (90, 0, 0)), 0)]
    for i, x in enumerate((-1.9, -1.15, 1.15, 1.9)): t = math.acos(x / 3.02); z = 5.92 + 1.02 * math.sin(t) - .2; h = .42 + .12 * (i % 2); L += [pipe([(x, 0, z), (x, 0, z - h)], .012, 4, 1, 'rope'), gilt(at(turn([(.0, -.10), (.085, -.145), (.10, -.14), (.06, -.07), (.035, -.01), (.0, 0)], 10, 'gold'), (x, 0, z - h)), 0), pipe([(x, 0, z - h - .12), (x, 0, z - h - .20)], .018, 5, 1, CORAL_)]
    L += [grass([(2.2, -.72, -.04), (-2.3, .74, -.04), (3.9, -.5, -.04), (-3.95, -.55, -.04)], .34, 4, 8)] + [ball((s * 3.9, .5, -.06), (.7, .6, .20), '#f2cd8c', 10, 5) for s in (1, -1)]; return done(L, reach=.45)
# ---------------------------------------------------------------- the floor of the top
@make('dawn_floor')
def _():
    """21 m of tiles, as good as flat: the sky at sunrise laid in stone. Night with gold stars in the west (-x), morning in the east; long rays lead to the three small crystals, each in its colour: fire -y (south), thunder -x (west), frost +y (north), gold to the great one, +x (east)."""
    P, F, K = [], [], []; g = rng(12)
    def quad(q, col, z): k = len(P); P.extend([(x, y, z) for x, y in q]); F.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)][:len(q) - 2]); K.extend([C(col) if isinstance(col, str) else col] * len(q))
    pol = lambda r, a: (math.cos(a) * r, math.sin(a) * r); base = [tone(C(SAND), 1.02), tone(C(PALE), .98), C(PALE), tone(C(SAND), 1.08)]; warm, cold = C('#ff9a78'), C('#4a62c8')
    def ring(r0, r1, n, pick, z, gap=.018, tw=0):
        for i in range(n):
            a, b = i / n * TAU + tw, (i + 1) / n * TAU + tw; m = (a + b) / 2; c = pick(i, m); ga0, ga1 = gap / r0 if r0 > .2 else 0, gap / r1; quad([pol(r0 + gap, a + ga0), pol(r1 - gap, a + ga1), pol(r1 - gap, b - ga1), pol(r0 + gap, b - ga0)], c, z + g.uniform(-.003, .003))
    def stone(k): return lambda i, a: (lambda q, e: mix(q, warm, .55 * max(0, e) ** 1.5 * k) if e > 0 else mix(q, cold, .75 * (-e) ** 1.3 * k))(base[g.randint(0, 4)], math.cos(a))
    ring(2.42, 3.65, 26, stone(.55), .034); ring(3.65, 4.80, 34, stone(.7), .034, tw=.05); ring(4.80, 5.88, 42, stone(.85), .034); ring(5.88, 6.32, 60, lambda i, a: (LAPIS, SKY)[i % 2] if math.cos(a) < .1 else (CORAL_, GOLDC)[i % 2], .038, .012); ring(6.32, 7.45, 50, stone(.95), .034, tw=.03); ring(7.45, 8.60, 58, stone(1.0), .034); ring(8.60, 8.92, 80, lambda i, a: GOLDC if i % 2 else (LAPIS if math.cos(a) < 0 else CORAL_), .038, .012); ring(8.92, 10.42, 64, stone(1.1), .034, tw=.02)
    ring(2.05, 2.42, 24, lambda i, a: (LAPIS, SKY)[i % 2], .038, .012)
    for i in range(16):      # rays between the tiles; the four long ones each in its colour
        a = i / 16 * TAU; long_ = i % 4 == 0; r = 6.9 if long_ else 4.6 if i % 2 == 0 else 3.4; w = .34 if long_ else .24; c = {0: GOLDC, 4: FROST_, 8: THUNDER_, 12: FIRE_}.get(i, '#ffb24a' if i % 2 == 0 else CORAL_)
        for sd, k in ((1, 1.05), (-1, .84)): q = [pol(2.46, a), pol(2.46, a + sd * w / 2.46), (math.cos(a) * r, math.sin(a) * r)]; q = q if sd > 0 else q[::-1]; quad(q[::-1] if 0 else [q[0], q[2], q[1]], tone(C(c), k), .046)
    # stars of gold in the night half
    for i in range(34):
        a, r = g.uniform(math.pi * .62, math.pi * 1.38), g.uniform(3.2, 10.0)
        if min(abs(math.atan2(math.sin(a - q), math.cos(a - q))) * r for q in (math.pi / 2, math.pi, math.pi * 1.5)) < .45: continue
        x, y = pol(r, a); s = g.uniform(.07, .17); t0 = g.uniform(0, 1); O = [(x + math.cos(t0 + q * TAU / 8) * (s if q % 2 == 0 else s * .36), y + math.sin(t0 + q * TAU / 8) * (s if q % 2 == 0 else s * .36)) for q in range(8)]
        for q in range(8): quad([(x, y), O[q], O[(q + 1) % 8]], tone(C(GOLDC), 1.08 if q % 2 else .92), .047)
    s = Skin(np.array(P, float), np.array(F)); s.c = np.array(K); n = np.cross(s.p[s.f[:, 1]] - s.p[s.f[:, 0]], s.p[s.f[:, 2]] - s.p[s.f[:, 0]])[:, 2] < 0; s.f[n] = s.f[n][:, ::-1]; s.n = np.tile(V(0, 0, 1.), (len(s.p), 1)); s.leaf = False
    b = turn([(10.72, -.55), (10.62, -.02), (10.50, .022), (6.0, .024), (.0, .024)], 72, JOINT); dye(b, SAND, ss(10.45, 10.5, np.hypot(b.p[:, 0], b.p[:, 1])))
    # the sun in the middle, let into the stone: a gold ring, a heart with a little light
    m = [gilt(turn([(2.04, .030), (1.98, .050), (1.78, .050), (1.72, .030)], 40, 'gold'), 0), glow(turn([(1.72, .040), (1.0, .046), (.0, .048)], 32, '#ffcf52'), None, .62)]; dye(m[1], '#ff8a4a', ss(.7, 1.72, np.hypot(m[1].p[:, 0], m[1].p[:, 1])) * .85)
    k = [gilt(at(at(slab(np.array([(-.10, .62), (.10, .62), (.01, 1.52), (-.01, 1.52)]), .012, .003, 'gold'), (0, 0, 0), (90, 0, 0)), (0, 0, .052), (0, 0, i * 30)), 0) for i in range(12)] + [gilt(turn([(.50, .046), (.46, .056), (.0, .058)], 24, 'gold'), 0)]
    return done([b, s] + m + k, reach=.10, ao=.25)
if __name__ == '__main__': run('ruins/goldsands')
