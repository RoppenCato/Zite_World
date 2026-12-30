"""The stand-ins, 4: the small things that make a square lived in, which Percy, AD's props have not. Read standins.py first. Owner: Chuck."""
from standins import *

WOOD, DARKW = "b9804a", "7a5238"


@K(["props/cat_a", "props/cat_b", "props/cat_c"], 70)
def _(m, i):
    """Asleep, curled, its tail before its nose."""
    c, belly, dark = [("f0943c", "fff0d8", "b4541e"), ("4a4468", "ffffff", "2e2946"), ("fff4e0", "ffffff", "e88a3a")][V(i)]
    m.ball(0, .15, 0, .25, c, 12, sy=.62, sx=1.15, sz=.95, low=shade(c, -.12)); m.ball(-.12, .17, -.04, .19, shade(c, .04), 10, sy=.8)
    if V(i) == 2: m.ball(-.10, .21, .03, .15, dark, 9, sy=.72); m.ball(.06, .23, -.08, .11, "6a4a3a", 8, sy=.6)      # three colours: patches in place of stripes
    else:
        for k in range(-1, 3): m.tube([(-.10 + k * .085, .15, .215), (-.11 + k * .085, .315, .06), (-.12 + k * .085, .29, -.13)], .024, dark if V(i) == 0 else belly if k == 2 else dark, 5)
    m.ball(.22, .175, .13, .152, c, 11, sy=.88); m.ball(.285, .13, .235, .066, belly, 8, sy=.7)
    for s in (-1, 1): m.lathe(.22 + s * .085, .262, .115, [(.058, 0, c if V(i) < 2 or s > 0 else dark), (.004, .13, shade(c, -.1))], 5); m.lathe(.225 + s * .085, .265, .135, [(.034, 0, "f2a0a8"), (.003, .09, "f2a0a8")], 4); m.box(.272 + s * .055, .185, .258, .045, .010, .01, "2a2030")
    m.ball(.30, .15, .292, .017, "e86a7e", 5)
    m.tube([(-.24, .08, -.02), (-.25, .06, .17), (-.08, .05, .28), (.10, .05, .31)], .05, c, 7, .034); m.ball(.13, .06, .31, .052, belly if V(i) else dark, 7)


@K("props/chess_table", 90)
def _(m, i):
    m.lathe(0, 0, 0, [(.30, -.04, DARKW), (.27, .05, WOOD), (.09, .14, WOOD), (.07, .45, shade(WOOD, .08)), (.16, .66, WOOD), (.2, .70, WOOD)], 10); m.box(0, .70, 0, .92, .07, .92, WOOD, bev=.02); m.box(0, .77, 0, .74, .012, .74, DARKW)
    for a in range(8):
        for b in range(8): m.box(-.294 + a * .084, .78, -.294 + b * .084, .083, .008, .083, "f3e4c4" if (a + b) % 2 else "8a5a40")
    def man(a, b, c, tall): m.lathe(-.294 + a * .084, .788, -.294 + b * .084, [(.028, 0, c), (.014, .03, c), (.012, tall * .6, c), (.022, tall * .75, shade(c, .1)), (.004, tall, c)], 7)
    for a, b, h in ((0, 0, .11), (4, 0, .15), (3, 0, .14), (7, 0, .10), (1, 1, .08), (2, 1, .08), (5, 2, .08), (6, 1, .08), (4, 3, .08), (5, 1, .12)): man(a, b, "fbf3e2", h)
    for a, b, h in ((0, 7, .11), (4, 7, .15), (2, 5, .12), (7, 7, .10), (1, 6, .08), (3, 4, .08), (5, 6, .08), (6, 6, .08), (7, 5, .08)): man(a, b, "5a3a68", h)
    for k in range(3): m.lathe(.40, .77, -.2 + k * .1, [(.022, 0, "fbf3e2"), (.004, .07, "fbf3e2")], 6)
    sr(m, 0, 0, .5, 0, .8)


@K("props/cups", 60)
def _(m, i):
    """Three mugs and a loaf on a board, for the top of a table."""
    m.box(-.06, 0, 0, .46, .025, .30, "d6a268", bev=.01); m.ball(-.12, .065, 0, .10, "d9964a", 9, sy=.62, sx=1.35); [m.tube([(-.2 + k * .07, .115, -.05), (-.18 + k * .07, .12, .05)], .008, "f6d9a0", 4) for k in range(3)]
    for x, z, a, c in ((.10, .17, 30, "7fb2d8"), (.24, -.08, 190, "e88a6a"), (-.34, .19, 280, "8cc07a")):
        m.lathe(x, 0, z, [(.055, 0, c), (.062, .12, shade(c, .08)), (.05, .115, "6a4028"), (.0, .10, "6a4028")], 9); q = math.radians(a); X, Z = math.sin(q), math.cos(q); m.tube([(x + X * .055, .095, z + Z * .055), (x + X * .105, .07, z + Z * .105), (x + X * .057, .03, z + Z * .057)], .011, c, 5)


@K(["props/snowman_a", "props/snowman_b"], 130)
def _(m, i):
    s = 1.0 if V(i) == 0 else .62; SNOW, BLUE = "ffffff", "cfdcf4"; hat = "4a5aa8" if V(i) == 0 else "e0584a"; scarf = "e0504a" if V(i) == 0 else "3fae8c"
    m.ball(0, .38 * s, 0, .52 * s, SNOW, 14, sy=.86, low=BLUE); m.ball(0, 1.02 * s, .02 * s, .37 * s, SNOW, 13, sy=.92, low=BLUE); m.ball(0, 1.52 * s, .04 * s, .26 * s, SNOW, 12, low=BLUE)
    m.lathe(0, 1.26 * s, .03 * s, [(.24 * s, 0, scarf), (.29 * s, .05 * s, shade(scarf, .08)), (.24 * s, .12 * s, scarf)], 14, cap=False); m.box(.13 * s, 1.02 * s, .30 * s, .12 * s, .28 * s, .05 * s, scarf, bev=.01)
    m.lathe(0, 1.50 * s, .28 * s, [(.05 * s, 0, "f08a30"), (.004, .01, "f08a30")], 7); m.tube([(0, 1.52 * s, .26 * s), (.02 * s, 1.50 * s, .52 * s)], .045 * s, "f08a30", 7, .006)
    for x in (-.09, .09): m.ball(x * s, 1.60 * s, .27 * s, .032 * s, "2c2438", 7)
    for k in range(5): a = math.radians(-50 + 25 * k); m.ball(math.sin(a) * .13 * s, (1.45 - math.cos(a) * .035 - .02) * s, (.285 - abs(math.sin(a)) * .03) * s, .016 * s, "2c2438", 5)
    for k in range(3): m.ball(0, (.86 + .15 * k) * s, (.375 - .02 * abs(k - 1)) * s, .03 * s, "2c2438", 6)
    for t in (-1, 1): m.tube([(t * .3 * s, 1.08 * s, 0), (t * .62 * s, 1.30 * s, .06 * s), (t * .80 * s, 1.52 * s, .05 * s)], .024 * s, "7a5238", 5, .014 * s); m.tube([(t * .66 * s, 1.35 * s, .06 * s), (t * .86 * s, 1.36 * s, .12 * s)], .014 * s, "7a5238", 4, .008 * s)
    if V(i) == 0: m.lathe(0, 1.72 * s, .02, [(.33, 0, hat), (.33, .03, hat), (.20, .04, "ffd45c"), (.20, .10, "ffd45c"), (.195, .11, hat), (.21, .36, shade(hat, .08)), (.0, .37, hat)], 14)
    else: m.lathe(0, 1.66 * s, .02, [(.25 * s, 0, "ffffff"), (.27 * s, .08 * s, "ffffff"), (.23 * s, .09 * s, hat), (.12 * s, .30 * s, shade(hat, .06)), (.03 * s, .42 * s, hat)], 12); m.ball(0, 2.1 * s, .02, .08 * s, "ffffff", 7)
    sr(m, 0, 0, .5 * s, 0, 1.8 * s)


@K("props/snow_lantern", 120)
def _(m, i):
    """A pail of water frozen, turned over, a candle set in it: it shines through the ice. Snow about its foot."""
    m.ball(0, .02, 0, .42, "ffffff", 12, sy=.32, low="e4ecfb"); m.lathe(0, .06, 0, [(.27, 0, ("bfe6ff", .35)), (.25, .20, ("ffe6b8", .75)), (.22, .42, ("cfeeff", .45)), (.17, .44, ("e8f8ff", .4)), (.15, .30, ("ffd890", .9)), (0, .28, ("ffd890", .9))], 9, smooth=False)
    m.lathe(0, .34, 0, [(.035, 0, "fff6e0"), (.035, .10, "fff6e0"), (0, .11, "fff6e0")], 6); m.lathe(0, .45, 0, [(.0, 0, ("ffb040", 1.)), (.035, .04, ("ffd060", 1.)), (0, .15, ("fff0b0", 1.))], 6)
    for k in range(4): a = k * 1.57 + .6; m.crystal(math.sin(a) * .34, .04, math.cos(a) * .34, .05, .20 + .05 * (k % 2), "bfe4ff", glow=.3, lean=(math.sin(a) * .3, math.cos(a) * .3))
    m.light(0, .45, 0, "lamp", "ffc070", 6., .8, 0); sr(m, 0, 0, .3, 0, .5)


@K(["props/fruit_crate_a", "props/fruit_crate_b", "props/fruit_crate_c"], 80)
def _(m, i):
    """Open, tilted a little towards him who looks: apples; pumpkins and cabbages; fish on ice."""
    g = np.random.default_rng(5 + V(i)); w = "c79560"
    m.box(0, 0, -.22, .66, .20, .12, DARKW, bev=.02); m.on(0, .06, 0, pitch=-13)
    m.box(0, 0, 0, .84, .05, .56, shade(w, -.1)); [m.box(0, .05 + .11 * k, s * .27, .86, .10, .035, shade(w, .05 * k), bev=.008) for k in range(2) for s in (-1, 1)]; [m.box(s * .415, .05 + .11 * k, 0, .035, .10, .56, shade(w, -.04 + .05 * k), bev=.008) for k in range(2) for s in (-1, 1)]
    if V(i) == 0:
        for k in range(22): x, z = -.33 + (k % 6) * .132 + .02 * g.random(), -.18 + (k // 6) * .12; c = ["e0483c", "e8644a", "9ccc4a", "f0b83c"][int(g.integers(4))]; m.ball(x, .19 + .03 * g.random() + (.07 if k % 5 == 2 else 0), z, .068, c, 8, sy=.92); m.box(x, .25 + (.07 if k % 5 == 2 else 0), z, .01, .03, .01, DARKW)
    elif V(i) == 1:
        for x, z, r in ((-.24, -.06, .15), (.05, .08, .13), (.27, -.08, .14)):
            c = "f08c34" if x != .05 else "7cbc50"; [m.ball(x + math.sin(a) * r * .42, .23, z + math.cos(a) * r * .42, r * .72, shade(c, .05 * (k % 2)), 7, sy=.95) for k, a in enumerate(np.arange(0, 6.28, 1.05))]; m.box(x, .23 + r * .6, z, .03, .07, .03, "5a7a3a")
    else:
        m.box(0, .1, 0, .78, .07, .5, "dcecfa", bev=.02)
        for k in range(5): x = -.28 + k * .14; m.ball(x, .20, .0, .055, ["7fa8d8", "8fc0c8", "e8a08c"][k % 3], 9, sz=3.4, sy=.7, low="eef6ff"); m.box(x, .185, -.21, .10, .02, .07, "6a90c0", taper=.2); m.ball(x + .02, .225, .14, .012, "2c2438", 5)
    m.on(); sb(m, 0, 0, .42, .3, 0, .34)


@K(["props/flower_tub_a", "props/flower_tub_b", "props/flower_tub_c"], 110)
def _(m, i):
    """Half a barrel full of flowers: sun, rose, moon."""
    g = np.random.default_rng(21 + V(i)); green = [["5f9a3e", "7cb850", "4f8a44"], ["5a9a5a", "80bc74", "4a8250"], ["3f7a8a", "5a9ab0", "4a6a9a"]][V(i)]; petal = [["ffd34c", "ff9e4a", "fff0b0", "ff7a5a"], ["ff9ac8", "ffc8e2", "fff4fa", "e070b0"], ["b8a0ff", "8fe8ff", "f0e4ff", "9a7af0"]][V(i)]; c = ["b9804a", "c08a5c", "6a5a86"][V(i)]
    m.lathe(0, -.05, 0, [(.36, 0, c), (.42, .22, shade(c, .08)), (.44, .44, shade(c, .05)), (.38, .43, "4a3428"), (0, .42, "4a3428")], 13); [m.lathe(0, y, 0, [(.40 + y * .06, 0, "6a6a7c"), (.425 + y * .06, .02, "84849a"), (.425 + y * .06, .07, "84849a"), (.40 + y * .06, .09, "6a6a7c")], 13, cap=False) for y in (.05, .27)]
    m.crown(0, .50, 0, .40, green[0], g, 30, .62, leaf=.17)
    for k in range(24):
        a, u = k * 2.4 + g.random() * .5, math.sqrt((k + .5) / 24); r = .50 * u; x, z = r * math.sin(a), r * math.cos(a); y = .84 - .26 * u * u + .05 * g.random(); q = petal[int(g.integers(4))]; w = .062 + .02 * g.random()
        for p in range(5): t = p * 1.2566 + a; m.ball(x + math.sin(t) * w, y - .01, z + math.cos(t) * w, w * .78, q, 6, sy=.42)
        m.ball(x, y + .015, z, w * .55, "ffe88a" if q not in ("ffd34c", "ff9e4a") else "b8622c", 6, sy=.7)
    sr(m, 0, 0, .43, 0, .7)


TUFTS = {"dragonspine/heather_a": ("6f8f5a", "b87ad8"), "dragonspine/alpine_a": ("7a9a5a", "f4f0ff"), "frostfang/frostflower_a": ("8fc0d8", "e8f6ff"), "evernight/starflower_a": ("4a5a9a", "e8d8ff"), "evernight/violetgrass_a": ("6a4ab0", "9a7af0"), "goldsands/aloe_a": ("6a9a6a", "f0a050"),
         "goldsands/desertrose_a": ("8a9a5a", "f07a9a"), "stormcoast/thrift_a": ("6a9a6a", "f0a0c8"), "sunblossom/daisy_a": ("6fae44", "fffdf4"), "sunblossom/buttercup_a": ("6fae44", "ffd84c"), "sunblossom/clover_a": ("5f9a3e", "f0c8f0")}


@K(["nature/" + k for k in TUFTS], 75)
def _(m, i):
    """Small green for the joints of the paving; Percy, AD's own of the same name stand there as a rule."""
    g = np.random.default_rng(3); a, b = TUFTS[i[7:]]; m.crown(0, .08, 0, .2, a, g, 16, .6, leaf=.1); [m.ball(.3 * (g.random() - .5), .2 + .08 * g.random(), .3 * (g.random() - .5), .028, b, 5) for _ in range(8)]
