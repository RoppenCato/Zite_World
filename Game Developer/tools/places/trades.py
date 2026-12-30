"""The stand-ins, 5: the stalls of the tailor and the scribe (docs/additions.md, 2). A roof in each town's own way (town/<hub>/booth), under it a loom and cloths, or a desk with rolls and a lamp. stalls.py sets them. Owner: Chuck.
A booth: 3.6 wide, 2.8 deep, open to +z; nothing under its front edge lower than 2.3 m, or it hangs before him who stands there."""
from standins import *

INK, PAPER, REDW = "2e3566", "fff0cf", "8a5636"


@K("props/loom_a", 120)
def _(m, i):
    for s in (-1, 1): m.box(s * .72, 0, -.30, .10, 1.85, .10, WOOD, bev=.02); m.box(s * .72, 0, .34, .10, .95, .10, WOOD, bev=.02); m.box(s * .72, .72, .02, .08, .09, .74, DARK, bev=.02); m.box(s * .72, 1.80, -.12, .08, .08, .5, DARK, bev=.02); m.box(s * .72, 0, .02, .16, .08, .95, DARK, bev=.02)
    for y, z, r in ((1.62, -.30, .075), (.80, .34, .085), (.42, .30, .11)): m.on(0, y, z, 0, 1, 0, 90); m.lathe(0, -.78, 0, [(r, 0, REDW), (r, 1.56, REDW)], 8); m.on()
    for k in range(22): x = -.60 + k * .057; m.tube([(x, 1.64, -.24), (x, 1.12, .06), (x, .87, .36)], .007, "fff6e6", 3)      # the threads
    cols = ["ff7a6a", "ffd76a", "1fb6b4", "fff6e6", "9a6ae0"]
    for k in range(9):      # what is woven already
        t = k / 9; a = np.array([0, .88, .37]); b = np.array([0, 1.18, .035]); p, q = a + (b - a) * t, a + (b - a) * (t + 1 / 9); c = cols[k % 5]
        m.raw([(-.62, p[1], p[2]), (.62, p[1], p[2]), (.62, q[1], q[2]), (-.62, q[1], q[2])], [(0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)], c)
    m.cloth(lambda u, v: ((u - .5) * 1.24, .80 - v * .42, .43 - .06 * v), 5, 2, "ff7a6a", "ffd76a", 5, part=None); m.box(0, 1.18, .02, 1.5, .10, .05, DARK, bev=.015); m.box(.25, 1.0, .30, .26, .05, .07, "e8b64a", bev=.02)
    for s in (-1, 1): m.box(s * .2, .10, .30, .16, .03, .5, WOOD, bev=.01)
    sb(m, 0, .02, .80, .48, 0, 1.0); sb(m, 0, -.30, .80, .10, 1.0, 1.85)


@K("props/cloth_rolls", 120)
def _(m, i):
    """Bolts on two boards, a basket of yarn before them."""
    for s in (-1, 1): m.box(s * .62, 0, 0, .07, 1.55, .42, WOOD, bev=.02)
    for y in (.32, .86, 1.40): m.box(0, y, 0, 1.24, .05, .44, WOOD, bev=.015)
    g = np.random.default_rng(3); C = ["1fb6b4", "ff7a6a", "9a6ae0", "ffd76a", "5b8fd6", "f47fb0", "9fcb45", "fff0d8", "c4453a"]
    for r, y in enumerate((.37, .91, 1.45)):
        for k in range(4 if r < 2 else 3): x = -.45 + k * .30 + (.15 if r == 2 else 0); c = C[(r * 4 + k * 2) % 9]; q = .125; m.on(x, y + q, 0, 0, 1, 90); m.lathe(0, -.27, 0, [(.03, -.02, "e8d4b0"), (q, 0, shade(c, -.1)), (q, .54, c), (.03, .56, "e8d4b0")], 9); m.on()
    m.cloth(lambda u, v: (-.60 + u * .26, .92 - v * .5, .235 + .02 * math.sin(u * 9)), 3, 1, "ff7a6a", part=None)
    m.lathe(.40, 0, .44, [(.13, 0, "a8794a"), (.19, .24, "c89a5a"), (.15, .22, DARK)], 9)
    for k in range(4): m.ball(.40 + math.sin(k * 1.6) * .08, .27 + .03 * (k % 2), .44 + math.cos(k * 1.6) * .08, .085, C[k], 7)
    sb(m, 0, .02, .66, .24, 0, 1.6)


@K("props/scribe_desk", 120)
def _(m, i):
    """His side is -z: the slope with the open leaf, the ink, the quill; the lamp to his left; rolls to buy before it."""
    for s in (-1, 1): m.box(s * .72, 0, 0, .30, .78, .62, REDW, bev=.03); [m.box(s * .72, .12 + k * .22, .315, .24, .16, .02, WOOD, bev=.01) for k in range(3)]; [m.ball(s * .72, .20 + k * .22, .335, .02, GOLD, 5) for k in range(3)]
    m.box(0, .78, 0, 1.85, .07, .78, WOOD, bev=.02); m.box(0, .30, .28, 1.2, .48, .03, shade(REDW, .1), bev=.01)
    m.on(.02, .86, -.14, 0, 1, 14); m.box(0, 0, 0, .62, .05, .42, DARK, bev=.01); m.box(0, .05, 0, .50, .012, .36, PAPER, bev=.003); [m.box(-.03 * (k % 2), .063, -.12 + k * .06, .36 - .05 * (k % 3), .004, .014, INK, bev=0) for k in range(5)]; m.on()
    m.lathe(.46, .85, -.18, [(.05, 0, INK), (.06, .06, INK), (.03, .08, INK), (.035, .10, GOLD)], 8); m.tube([(.46, .92, -.18), (.50, 1.06, -.16), (.57, 1.20, -.12)], .022, "ffffff", 5, .004)
    m.lathe(-.62, .85, -.12, [(.11, 0, GOLD), (.03, .05, GOLD), (.03, .28, GOLD), (.10, .31, GOLD)], 9); m.ball(-.62, 1.24, -.12, .095, ("ffd27a", .95), 9); m.lathe(-.62, 1.20, -.12, [(.17, .06, "2fae9e"), (.05, .22, "2fae9e"), (.02, .27, GOLD)], 9, cap=False); m.light(-.62, 1.25, -.12, "lamp", "ffd27a", 7, .9)
    for k in range(5):      # the rolls, ribbons in the colours of what is in them
        x = -.30 + k * .26; c = ["ff7a6a", "ffd24a", "5b8fd6", "9fcb45", "9a6ae0"][k]; m.on(x, .90, .22, 9 * math.sin(k * 2.2), 1, 90); m.lathe(0, -.15, 0, [(.055, 0, "e2c78e"), (.052, .30, PAPER)], 8); m.lathe(0, -.025, 0, [(.060, 0, c), (.060, .05, c)], 8); m.on()
    sb(m, 0, 0, .92, .39, 0, .85)


@K("props/scroll_rack", 120)
def _(m, i):
    """Lozenges full of rolls."""
    m.box(0, 0, 0, 1.30, .12, .40, DARK, bev=.02); m.box(0, .12, -.17, 1.22, 1.5, .04, shade(REDW, -.2), bev=.01); [m.box(s * .62, .1, 0, .07, 1.55, .38, WOOD, bev=.02) for s in (-1, 1)]; m.box(0, 1.62, 0, 1.36, .07, .42, WOOD, bev=.02)
    for a in range(3):
        for s in (-1, 1): m.tube([(-.58, .16 + .48 * a + (.48 if s < 0 else 0), .15), (.58, .16 + .48 * a + (0 if s < 0 else .48), .15)], .022, WOOD, 4)
    g = np.random.default_rng(8); C = ["ff7a6a", "ffd24a", "5b8fd6", "9fcb45", "9a6ae0", "1fb6b4"]
    for a in range(6):
        for b in range(7):
            if g.random() < .16: continue
            x = -.50 + b * .167 + .05 * (a % 2); y = .22 + a * .235; m.on(x, y, 0, 0, 1, 90); m.lathe(0, -.12, 0, [(.056, 0, PAPER), (.056, .30, PAPER), (.02, .29, "c8a868")], 7); m.on()
            if g.random() < .5: m.on(x, y, 0, 0, 1, 90); m.lathe(0, .08, 0, [(.06, 0, C[(a + b) % 6]), (.06, .04, C[(a + b) % 6])], 7); m.on()
    m.ball(-.42, 1.76, 0, .10, ("8ff8e8", .7), 8); m.box(.25, 1.69, 0, .34, .08, .24, "4a5ac0", yaw=14, bev=.02); m.box(.24, 1.77, .01, .30, .07, .22, "c4453a", yaw=-8, bev=.02)
    sb(m, 0, 0, .68, .22, 0, 1.7)


@K(["props/sign_tailor", "props/sign_scribe"], 160)
def _(m, i):
    """Hangs from a beam at y = 0, .8 m down: a spool with its needle; a roll with its quill."""
    for s in (-1, 1): m.tube([(s * .2, 0, 0), (s * .2, -.16, 0)], .012, IRON, 4)
    if "tailor" in i:
        m.box(0, -.24, 0, .52, .09, .20, WOOD, bev=.03); m.lathe(0, -.60, 0, [(.13, 0, "ff7a6a"), (.16, .09, "ff9a8a"), (.16, .27, "ff7a6a"), (.13, .36, "ff9a8a")], 10); m.box(0, -.69, 0, .52, .09, .20, WOOD, bev=.03); m.tube([(-.30, -.74, .12), (.32, -.18, .12)], .018, "e8ecf4", 5, .006); m.tube([(-.30, -.74, .12), (-.40, -.60, .10), (-.18, -.52, .14), (.10, -.44, .16)], .009, "ff7a6a", 4)
    else:
        m.box(0, -.66, 0, .44, .44, .04, PAPER, bev=.01); [m.lathe(0, 0, 0, [(0.001, 0, PAPER)], 3) for _ in ()]
        for y in (-.22, -.68): m.on(0, y, 0, 0, 1, 0, 90); m.lathe(0, -.30, 0, [(.035, 0, GOLD), (.035, .04, GOLD), (.062, .05, "ecd29a"), (.062, .55, "ecd29a"), (.035, .56, GOLD), (.035, .60, GOLD)], 8); m.on()
        [m.box(-.02, -.34 - k * .07, .024, .28 - .06 * (k % 2), .02, .006, INK, bev=0) for k in range(4)]; m.tube([(.05, -.60, .07), (.18, -.38, .08), (.33, -.12, .07)], .035, "ffffff", 5, .005)


# ---------------------------------------------------------------- nine roofs
def four(m, c, h=2.4, r=.08, back=None, w=1.62, d=1.18):
    for s in (-1, 1): m.lathe(s * w, 0, d, [(r * 1.3, -.6, shade(c, -.2)), (r, .2, c), (r * .85, h, c)], 7); m.lathe(s * w, 0, -d, [(r * 1.3, -.6, shade(c, -.2)), (r, .2, c), (r * .85, back or h, c)], 7); [sr(m, s * w, z, r + .03, -.5, h) for z in (-d, d)]


def seen(m): lantern(m, 1.25, 2.55, .95, s=.8)


@K("town/millbrook/booth", 220)
def _(m, i):
    """A little gable of green shingles, blue posts, flowers along its eaves."""
    four(m, "5b8fd6", 2.45); m.box(0, 2.38, 1.18, 3.5, .13, .13, "fbf4e4", bev=.02); m.box(0, 2.38, -1.18, 3.5, .13, .13, "fbf4e4", bev=.02); m.gable(2.5, 3.3, .95, "86b84a", y=2.5, over=.28, rows=5, yaw=90, gable="fbf4e4", ridge="5b8fd6"); m.box(0, 0, -1.2, 3.2, 1.0, .07, "fbf4e4", bev=.02)
    [flowerbox(m, x, 2.52, 1.34, 1.0) for x in (-1.0, 1.0)]; sb(m, 0, -1.2, 1.6, .06, 0, 1.0); seen(m)


@K("town/lanternroot/booth", 220)
def _(m, i):
    """The cap of a great mushroom upon four roots, its underside shines."""
    c, d = "9a5ac8", "7a5a4a"
    for sx in (-1, 1):
        for sz in (-1, 1): m.tube([(sx * 1.75, -.5, sz * 1.25), (sx * 1.60, .8, sz * 1.16), (sx * 1.52, 1.7, sz * 1.06), (sx * 1.1, 2.75, sz * .7)], .13, d, 7, .08); sr(m, sx * 1.62, sz * 1.17, .13, -.5, 2.4)
    m.lathe(0, 2.42, 0, [(.3, .42, ("ffe0f4", .5)), (1.6, .16, ("ffb0e0", .55)), (2.35, .0, ("ff9ad8", .5)), (2.42, .10, c), (2.15, .55, shade(c, .1)), (1.45, 1.02, shade(c, .2)), (.6, 1.30, shade(c, .28)), (.02, 1.36, shade(c, .3))], 20, ry=.72, cap=False)
    g = np.random.default_rng(5)
    for k in range(13): a = k * 2.4; r = .5 + 1.5 * g.random(); m.ball(math.sin(a) * r, 2.42 + 1.28 - .20 * r * r + .02, math.cos(a) * r * .72, .10 + .09 * g.random(), ("fff0b8", .55), 7, .5)
    m.light(0, 2.4, .2, "lamp", "ff9ad8", 8, .9); seen(m)


@K("town/anvilrest/booth", 220)
def _(m, i):
    """Hewn stone, slates, a chain with a lamp: dwarves build a stall for a thousand years."""
    for sx in (-1, 1):
        for sz in (-1, 1): m.box(sx * 1.60, -.5, sz * 1.16, .44, 1.2, .44, "a89aa8", bev=.05); m.box(sx * 1.60, .7, sz * 1.16, .34, 1.75, .34, "b8aab4", bev=.04); m.box(sx * 1.60, 2.36, sz * 1.16, .46, .16, .46, GOLD, bev=.03); sb(m, sx * 1.60, sz * 1.16, .22, .22, -.5, 2.5)
    for z in (-1.16, 1.16): m.box(0, 2.50, z, 3.7, .24, .30, "8a7484", bev=.04)
    m.gable(2.6, 3.5, 1.0, "5a6a9a", y=2.70, over=.24, rows=5, swoop=.05, yaw=90, gable="a89aa8", ridge=GOLD); m.box(0, 0, -1.18, 2.9, 1.1, .16, "a89aa8", bev=.03); sb(m, 0, -1.18, 1.45, .09, 0, 1.1); [m.lathe(x, 2.54, 1.33, [(.10, 0, GOLD), (.02, .05, GOLD)], 6) for x in (-1.1, 0)]; seen(m)


@K("town/aurenhal/booth", 260)
def _(m, i):
    """White and gold, a turquoise tent roof that rises to a point."""
    four(m, "ffffff", 2.55, .07); [m.ball(s * 1.62, 2.62, z, .11, GOLD, 7) for s in (-1, 1) for z in (-1.18, 1.18)]; m.box(0, 2.42, 1.18, 3.3, .10, .10, GOLD, bev=.02); m.box(0, 2.42, -1.18, 3.3, .10, .10, GOLD, bev=.02)
    def top(u, v): a = 2 * math.pi * u; r = 1 - v; q = r ** 1.5; x, z = math.sin(a), math.cos(a); k = 1 / max(abs(x), abs(z)) ** .72; return (x * k * 1.86 * (1 - (1 - q)), 2.52 + 1.45 * (1 - r ** .62), z * k * 1.42 * q)
    m.cloth(top, 24, 6, "1fb6b4", "ffffff", 12, part=None); m.lathe(0, 3.92, 0, [(.05, 0, GOLD), (.13, .10, GOLD), (.03, .22, GOLD), (.012, .55, GOLD)], 7); m.cloth(lambda u, v: ((u - .5) * 3.3, 2.44 - v * .16 * (1 if int(u * 16) % 2 else .5), 1.25), 16, 1, "1fb6b4", GOLD, 8); seen(m)


@K("town/saffra/booth", 240)
def _(m, i):
    """Orange and cream cloth over a high pole, a carpet for a back wall, tassels."""
    four(m, "a8743c", 2.45, .07)
    def roof(u, v): x = (u - .5) * 3.7; z = 1.5 - v * 3.0; e = abs(u - .5) * 2; f = abs(v - .5) * 2; return (x, 2.45 + 1.0 * (1 - max(e, f)) ** .8 + .06 * math.cos(u * 25) * f, z)
    m.cloth(roof, 14, 10, "ff8a4a", "fff0c8", 7, part=None); m.lathe(0, 3.4, 0, [(.04, 0, GOLD), (.12, .10, GOLD), (.02, .22, GOLD), (.01, .5, GOLD)], 7); m.cloth(lambda u, v: ((u - .5) * 3.7, 2.45 - v * .15, 1.5), 14, 1, "c4453a", GOLD, 14); [m.ball(-1.7 + k * .425, 2.27, 1.5, .045, GOLD, 5) for k in range(9)]
    m.cloth(lambda u, v: ((u - .5) * 3.1, 2.35 - v * 2.2, -1.22 + .03 * math.sin(u * 14)), 10, 1, "b8324a", "2a6fd0", 5, part=None); m.cloth(lambda u, v: ((u - .5) * 2.3, 2.1 - v * 1.7, -1.19 + .03 * math.sin(u * 10)), 6, 1, "e8a03a", "2ec4c4", 3, part=None); seen(m)


@K("town/stiltmere/booth", 220)
def _(m, i):
    """Bent reed on crooked poles, floats and shells on a line."""
    for sx in (-1, 1):
        for sz in (-1, 1): m.tube([(sx * 1.68, -.4, sz * 1.22), (sx * 1.58, 1.2, sz * 1.16), (sx * 1.64, 2.6, sz * 1.12)], .075, "8a7a5a", 7, .06); sr(m, sx * 1.62, sz * 1.18, .11, -.4, 2.4)
    for r in range(4):      # bundles of reed, one row over the other
        for k in range(10):
            x = -1.89 + k * .42; t = r / 4; c = shade("c8b06a" if (k + r) % 3 else "9aa860", .07 * math.sin(k * 1.3 + r)); w = .23; y = 2.40 + .98 * t + .03 * math.sin(k * 3.7 + r); lo, hi = 1.66 - 1.52 * t, 1.66 - 1.52 * t - .52
            for q in (-1, 1): V = [(x - w, y - .04, q * lo), (x, y + .13, q * lo), (x + w, y - .04, q * lo), (x - w, y + .36, q * hi), (x, y + .46, q * hi), (x + w, y + .36, q * hi)]; I = [(0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4)]; m.raw(V, I if q > 0 else [t_[::-1] for t_ in I], c); m.raw(V, [t_[::-1] for t_ in I] if q > 0 else I, shade(c, -.3))
    m.tube([(-2.05, 3.42, 0), (0, 3.36, 0), (2.05, 3.44, 0)], .11, "8a7a5a", 7); m.tube([(-1.6, 2.38, 1.24), (0, 2.30, 1.3), (1.6, 2.38, 1.24)], .015, ROPE, 4); [m.ball(-1.3 + k * .52, 2.29 + .02 * abs(k - 2.5), 1.29, .055, ["7ff0c8", "ff9a6a", "f0e0c8"][k % 3], 6) for k in range(4)]
    m.cloth(lambda u, v: ((u - .5) * 3.0, 2.2 - v * 2.0, -1.18 + .04 * math.sin(u * 18)), 12, 1, "a8a070", "8a9060", 12, part=None); seen(m)


@K("town/emberhall/booth", 240)
def _(m, i):
    """Crossed beams with heads carved in them, furs over them, snow on top."""
    for z in (-1.18, 1.18):
        for s in (-1, 1): m.tube([(s * 1.78, -.4, z), (s * 1.62, 1.2, z), (s * .95, 2.9, z), (-s * .30, 4.0, z)], .11, "7a4e34", 7, .075); sr(m, s * 1.68, z, .14, -.4, 1.9)
        m.box(0, 2.42, z, 2.9, .13, .13, "8a5a3a", bev=.03)
    for s in (-1, 1): m.cloth(lambda u, v: (s * (.05 + v * 1.62), 3.80 - 1.62 * v ** .92 + .05 * math.sin(u * 17 + v * 5), (u - .5) * (3.0 + .14 * math.sin(v * 9))), 8, 5, "b08a68", part=None); m.cloth(lambda u, v: (s * (.02 + v * .95), 3.92 - 1.02 * v ** .95 + .03 * math.sin(u * 13), (u - .5) * 3.05), 8, 3, "f4f8ff", part=None)
    m.tube([(0, 3.86, -1.6), (0, 3.86, 1.6)], .10, "7a4e34", 7); m.cloth(lambda u, v: ((u - .5) * (2.0 + v * 1.0), 2.4 - v * 2.1, -1.20 + .05 * math.sin(u * 15)), 8, 2, "9a7454", part=None); m.on(0, 2.62, 1.30, 0, 1, 90); m.lathe(0, -.03, 0, [(.34, 0, "3f7fc0"), (.34, .06, "5b9fe0"), (.12, .08, GOLD), (.02, .14, GOLD)], 12); m.on(); seen(m)


@K("town/gullsrest/booth", 240)
def _(m, i):
    """A boat turned over upon four posts: it leaks no more than it did."""
    four(m, "8a9ab0", 2.4, .08); [m.box(0, 2.34, z, 3.5, .12, .14, "8a9ab0", bev=.02) for z in (-1.18, 1.18)]
    n = 12
    def hull(u, v): t = (u - .5) * 2; w = 1.62 * (1 - abs(t) ** 2.6) + .02; a = math.pi * v; return (t * 2.35, 2.42 + 1.05 * math.sin(a) ** .8 * (1 - .25 * abs(t) ** 3) + .22 * abs(t) ** 3, math.cos(a) * w)
    m.cloth(hull, 14, 10, "4f86c0", part=None); [m.tube([hull(u, v) for u in np.linspace(.01, .99, 13)], .045, c, 5) for v, c in ((.02, "fff6e6"), (.98, "fff6e6"), (.25, "fff6e6"), (.75, "fff6e6"), (.5, "c4453a"))]
    m.cloth(lambda u, v: ((u - .5) * 3.1, 2.3 - v * 2.0, -1.2 + .05 * math.sin(u * 12)), 8, 1, "fff6e6", "7ab0d8", 6, part=None); m.lathe(-1.62, 1.55, 1.30, [(.24, 0, "c4453a"), (.30, .05, "fff6e6"), (.24, .10, "c4453a")], 10, cap=False); seen(m)


@K("town/lastlight/booth", 240)
def _(m, i):
    """Night-blue canvas with the stars sewn on that went out up there; a shard for a lamp."""
    four(m, "5a5480", 2.5, .08)
    def roof(u, v): x = (u - .5) * 3.8; z = 1.55 - v * 3.0; return (x, 2.42 + .95 * math.sin(math.pi * min(1, v * 1.1 + .02)) ** .7 * (1 - .35 * abs(u - .5) * 2) - .05 * math.cos(u * 19), z)
    m.cloth(roof, 12, 9, "2e3a7a", part=None); m.cloth(lambda u, v: ((u - .5) * 3.8, 2.40 - v * (.10 + .10 * (int(u * 12) % 2)), 1.56), 12, 1, "7ff0f0", "2e3a7a", 12); g = np.random.default_rng(6)
    for k in range(16): p = roof(.08 + .84 * g.random(), .06 + .5 * g.random()); m.ball(p[0], p[1] + .02, p[2] + .02, .035 + .035 * g.random(), ("d8f8ff", .9), 5)
    m.cloth(lambda u, v: ((u - .5) * 3.1, 2.4 - v * 2.2, -1.2 + .05 * math.sin(u * 13)), 8, 1, "3a3568", part=None); m.crystal(1.25, 2.02, .95, .09, .40, "4fd8e8", glow=.95); m.tube([(1.25, 2.6, .95), (1.25, 2.4, .95)], .012, IRON, 4); m.light(1.25, 2.2, .95, "lamp", "7ff0f0", 9, 1.)
