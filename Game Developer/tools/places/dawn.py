"""The stand-ins, 6: the Dawn Stair in the Golden Sands (docs/additions.md, 6). dawn_lay.py sets them. The crystals are Percy, AD's (drop 40). Owner: Chuck."""
from standins import *

G = "ruins/goldsands/dawn_"
SAND, PALE, LAPIS, SUN = "e2bf88", "f2dcb0", "2a5fc0", ("ffcf5a", .7)


def slab(m, x, z, w, d, y0, y1, c, yaw=0, seed=0):
    """A flat hewn stone, its corners worn."""
    g = np.random.default_rng(seed + 31); hw, hd = w / 2, d / 2; P = [(-hw + .10 * g.random(), hd - .05 * g.random()), (-hw * .3, hd + .03 * g.random()), (hw * .4, hd - .04 * g.random()), (hw - .12 * g.random(), hd - .06 * g.random()), (hw - .05 * g.random(), -hd), (-hw + .05 * g.random(), -hd)]; a = math.radians(yaw)
    P = [(x + p * math.cos(a) + q * math.sin(a), z - p * math.sin(a) + q * math.cos(a)) for p, q in P]; m.slab(P[::-1], y0, y1, c, shade(c, -.22))


@K([G + "step_a", G + "step_b", G + "step_c"], 420)
def _(m, i):
    """One step, .72 deep, 3.6 long along z, so that it can lean with the ground across the way; one comes up towards -x. Its top is at y = 0, its foot well down in the slope. a whole, b of two stones, c three worn ones."""
    k = V(i); m.on(0, 0, 0, 90)
    if k == 0: slab(m, 0, 0, 3.6, .72, -.46, 0, PALE, seed=1); m.box(0, -.075, .355, 1.1, .05, .03, LAPIS, bev=.005)
    elif k == 1: slab(m, -.86, 0, 1.84, .72, -.46, 0, PALE, seed=2); slab(m, .94, .01, 1.70, .70, -.46, -.012, SAND, seed=3)
    else: slab(m, -1.02, 0, 1.52, .72, -.46, 0, SAND, seed=4); slab(m, .42, .03, 1.24, .66, -.46, -.02, PALE, yaw=2, seed=5); slab(m, 1.42, -.03, .68, .60, -.46, -.03, SAND, yaw=-5, seed=6)
    m.on(); sb(m, 0, 0, .36, 1.8, -.46, 0)


@K(G + "landing", 700)
def _(m, i):
    """Where the steps join the round floor: three great slabs, 5.7 along x, 4.8 along z, their top at y = 0, a band of lapis; a low kerb on the side that falls away (-x) and round its corner."""
    for k, c in enumerate((PALE, SAND, PALE)): slab(m, -1.9 + 1.9 * k, 0, 1.86, 4.8, -1.5, 0 - .004 * k, c, seed=20 + k)
    m.box(1.0, -.02, 0, .12, .028, 4.5, LAPIS, bev=.004)
    m.box(-2.72, -1.5, 0, .38, 1.86, 4.9, SAND, bev=.06); m.box(-2.72, .36, 0, .46, .10, 4.9, LAPIS, bev=.03); m.box(-1.95, -1.5, -2.28, 1.3, 1.86, .38, SAND, bev=.06); m.box(-1.95, .36, -2.28, 1.3, .10, .46, LAPIS, bev=.03)
    for z in (-2.28, 2.28): m.box(-2.72, .46, z, .30, .34, .30, PALE, bev=.03); m.ball(-2.72, .94, z, .16, GOLD, 8)
    sb(m, 0, 0, 2.85, 2.4, -1.5, 0); sb(m, -2.72, 0, .22, 2.45, 0, .7); sb(m, -1.95, -2.28, .65, .22, 0, .7)


@K(G + "rail", 420)
def _(m, i):
    """3 m along z: two short posts with a sun on each, a bronze rope between. Joins end to end, and leans along with the slope of the way."""
    for s in (-1, 1): m.box(0, -.9, s * 1.5, .34, 1.05, .34, SAND, bev=.04); m.box(0, .15, s * 1.5, .24, .72, .24, PALE, bev=.03); m.box(0, .87, s * 1.5, .34, .10, .34, LAPIS, bev=.02); m.ball(0, 1.07, s * 1.5, .12, GOLD, 8)
    for y, h in ((.80, .16), (.45, .12)): m.tube([(0, y - h * 4 * t * (1 - t), -1.4 + 2.8 * t) for t in np.linspace(0, 1, 7)], .030, "c08a3a", 5)
    sb(m, 0, 0, .12, 1.5, -.8, 1.0)


@K(G + "lamp", 600)
def _(m, i):
    """A bowl on a pillar with a splinter of light in it: by night they show the way round the mountain."""
    m.box(0, -.8, 0, .56, 1.0, .56, SAND, bev=.05); m.lathe(0, .2, 0, [(.17, 0, PALE), (.13, .5, PALE), (.15, .95, PALE), (.32, 1.10, GOLD), (.36, 1.24, GOLD), (.28, 1.25, "8a5a2a")], 10); [m.crystal(x, 1.36, z, r, h, "ff9a4a", "fff0b0", .95, (x, z)) for x, z, r, h in ((0, 0, .10, .52), (.10, .04, .06, .30), (-.08, .07, .06, .26))]
    m.light(0, 1.75, 0, "lamp", "ffc070", 10, 1.0); sr(m, 0, 0, .30, -.8, 1.3)


@K(G + "shrine", 700)
def _(m, i):
    """Where one gets one's breath: a niche with a small sun over a bowl of water, a seat at each side. Its back to the rock, 4.4 wide."""
    m.box(0, -1.2, -.35, 4.4, 1.24, 1.5, SAND, bev=.06); m.box(0, .02, -.66, 2.3, 3.0, .62, PALE, taper=.10, bev=.06); m.box(0, 3.0, -.62, 2.6, .24, .84, LAPIS, bev=.04); m.box(0, 3.24, -.62, 2.0, .20, .66, GOLD, bev=.04)
    m.arch(1.62, 2.7, .30, 1.16, 2.35, SAND, z=-.28, y=.05); m.box(0, .10, -.36, 1.14, 2.0, .04, "3a4a9a", bev=.01)      # the niche, blue as the sky before sunrise
    m.on(0, 1.72, -.30, 0, 1, 90); m.lathe(0, 0, 0, [(.36, 0, GOLD), (.36, .05, GOLD), (.25, .06, SUN), (.02, .12, SUN)], 16); m.on(); [m.box(math.sin(a) * .46, 1.72 + math.cos(a) * .46 - .06, -.28, .05, .12, .03, GOLD, bev=.01) for a in np.linspace(0, 6.283, 13)[:-1] if math.cos(a) > -.8]
    m.lathe(0, .04, .02, [(.22, 0, PALE), (.14, .16, PALE), (.14, .46, PALE), (.44, .66, GOLD), (.46, .74, GOLD), (.38, .70, ("7fd8e8", .45))], 14)
    for s in (-1, 1): m.box(s * 1.66, .04, -.36, .94, .40, .60, PALE, bev=.04); m.box(s * 1.66, .44, -.36, 1.0, .07, .66, LAPIS, bev=.02); m.lathe(s * 1.98, .51, -.45, [(.09, 0, "b8543a"), (.15, .16, "d8704a"), (.07, .32, "c8684a"), (.10, .37, "e08a60")], 8) if s > 0 else None
    m.light(0, 1.7, .35, "glow", "ffcf7a", 9, .9); sb(m, 0, -.66, 1.15, .31, 0, 3.4); sb(m, 0, -.36, 2.16, .33, -1, .5); sr(m, 0, .02, .42, 0, .8)


@K(G + "gate", 1600)
def _(m, i):
    """At the foot: two slender stones with the rising sun between them, high over whoever goes through. The way through is 5 wide, 5.4 high."""
    for s in (-1, 1): m.box(s * 3.1, -1.4, 0, 1.5, 1.9, 1.5, SAND, bev=.08); m.box(s * 3.1, .5, 0, 1.06, 6.2, 1.06, PALE, taper=.16, bev=.05); m.box(s * 3.1, 2.2, 0, 1.14, .24, 1.14, LAPIS, bev=.03); m.box(s * 3.1, 4.9, 0, 1.02, .24, 1.02, LAPIS, bev=.03); m.lathe(s * 3.1, 6.7, 0, [(.52, 0, GOLD), (.02, .9, GOLD)], 4, smooth=False); sb(m, s * 3.1, 0, .72, .72, -1.4, 6.6)
    m.tube([(-3.0 + 6.0 * t, 5.9 + 1.0 * math.sin(math.pi * t), 0) for t in np.linspace(0, 1, 13)], .17, GOLD, 8); m.on(0, 6.9, 0, 0, 1, 90); m.lathe(0, -.12, 0, [(.90, 0, GOLD), (.95, .12, GOLD), (.90, .24, GOLD)], 22, cap=False); m.lathe(0, -.07, 0, [(.02, -.02, SUN), (.80, 0, SUN), (.80, .14, SUN), (.02, .16, SUN)], 22); m.on()
    for a in np.linspace(-1.75, 1.75, 11): m.on(0, 6.9, 0, 0, 1, 0, -math.degrees(a)); m.lathe(0, 1.02, 0, [(.10, 0, GOLD), (.015, .62 if abs(a) < .1 or int(round(a / .35)) % 2 == 0 else .38, GOLD)], 5)
    m.on(); m.light(0, 6.9, .8, "glow", "ffcf7a", 14, 1.1)


@K(G + "needle", 3200)
def _(m, i):
    """Two of them stand where one comes up: 12 m, slender, a point of gold that shines by night. From the road they are what one asks about."""
    m.box(0, -1.2, 0, 1.9, 1.7, 1.9, SAND, bev=.08); m.box(0, .5, 0, 1.2, 9.6, 1.2, PALE, taper=.34, bev=.05); m.box(0, 1.5, 0, 1.3, .26, 1.3, LAPIS, bev=.03); m.box(0, 5.4, 0, 1.12, .26, 1.12, LAPIS, bev=.03); m.box(0, 9.7, 0, .96, .5, .96, GOLD, bev=.04)
    m.lathe(0, 10.2, 0, [(.62, 0, GOLD), (.02, 1.9, "fff0b0")], 4); m.light(0, 11.2, 0, "glow", "ffcf7a", 26, 1.4); sb(m, 0, 0, .95, .95, -1.2, .5); sb(m, 0, 0, .6, .6, .5, 10)


@K(G + "floor", 900)
def _(m, i):
    """The top's own floor, 21 m across and as good as flat: rings of pale stone and lapis, a sun whose long rays go to fire, frost and the great one, and to where one comes up."""
    n = 48
    def ring(r0, r1, y, c, c2=None, k=1):
        for j in range(n): a, b = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n; q = c2 if c2 and (j // k) % 2 else c; m.raw([(math.sin(a) * r0, y, math.cos(a) * r0), (math.sin(a) * r1, y, math.cos(a) * r1), (math.sin(b) * r1, y, math.cos(b) * r1), (math.sin(b) * r0, y, math.cos(b) * r0)], [(0, 1, 2), (0, 2, 3)], q)
    ring(0, 2.1, .045, GOLD); ring(2.1, 2.4, .045, LAPIS); ring(2.4, 5.9, .04, PALE, SAND, 2); ring(5.9, 6.3, .045, LAPIS, "3f86d8", 2); ring(6.3, 8.6, .04, SAND, PALE, 3); ring(8.6, 8.9, .045, GOLD); ring(8.9, 10.5, .035, PALE, SAND, 4)
    m.lathe(0, 0, 0, [(10.62, -.5, shade(SAND, -.2)), (10.5, .035, SAND)], n, cap=False)
    for k in range(16): a = k * math.pi / 8; r = 5.7 if k % 4 == 0 else 4.7 if k % 2 == 0 else 3.6; w = .46 if k % 2 == 0 else .30; c, s = math.cos(a), math.sin(a); m.raw([(s * 2.3 - c * w, .052, c * 2.3 + s * w), (s * 2.3 + c * w, .052, c * 2.3 - s * w), (s * r, .052, c * r)], [(0, 1, 2)], GOLD if k % 2 == 0 else "e88a3a")
    sr(m, 0, 0, 10.5, -.5, .035)      # one stands on it


THREE = {"fire": ("ff5a2a", "ffd06a"), "frost": ("5ab8ff", "ecfaff"), "thunder": ("9a5aff", "fff27a")}


@K([G + q for q in THREE], 700)
def _(m, i):
    """One of the three that want a spell: knee-high stone, the crystal to 1.9 m, so that one looks over it."""
    q = i.rsplit("_", 1)[1]; c, c2 = THREE[q]; m.lathe(0, -.5, 0, [(.86, 0, SAND), (.82, .62, SAND), (.62, .66, PALE), (.52, 1.0, PALE), (.66, 1.10, GOLD), (.62, 1.18, "6a4a3a")], 8, smooth=False); [m.box(math.sin(a) * .57, .22, math.cos(a) * .57, .16, .16, .04, c, yaw=math.degrees(a), bev=.02) for a in np.arange(4) * math.pi / 2 + math.pi / 4]
    if q == "fire": P = [(0, 0, .20, 1.25, 0, 0), (.20, .06, .12, .85, .30, .1), (-.18, .10, .12, .80, -.28, .16), (.02, -.2, .12, .74, .05, -.3), (.05, .22, .08, .5, .1, .4)]
    elif q == "frost": P = [(0, 0, .17, 1.22, 0, 0), (.22, 0, .13, .95, 0, 0), (-.21, .05, .13, .80, 0, 0), (.06, .22, .11, .62, 0, 0), (-.05, -.22, .12, .70, 0, 0), (.30, .2, .07, .36, 0, 0)]
    else: P = [(0, 0, .15, 1.30, .10, .04), (.18, .08, .10, .70, .6, .2), (-.17, .06, .10, .92, -.45, .1), (.05, -.19, .10, .62, .1, -.7), (-.08, .2, .08, .5, -.3, .7)]
    [m.crystal(x, .62, z, r, h, c, c2, .85, (lx, lz), sides=6 if q == "frost" else 5, turn=k * 31) for k, (x, z, r, h, lx, lz) in enumerate(P)]; m.light(0, 1.3, 0, "glow", c, 7, .8); sr(m, 0, 0, .74, -.5, 1.6)


@K(G + "great", 3200)
def _(m, i):
    """The great one, 9 m high: pale as the sky before the sun comes; a ring of gold round its foot. One sees it from the road, 60 m further down."""
    m.lathe(0, -.8, 0, [(2.7, 0, SAND), (2.65, 1.02, SAND), (2.2, 1.05, PALE), (2.1, 1.32, PALE), (1.5, 1.36, PALE)], 12, smooth=False); m.lathe(0, .5, 0, [(1.72, 0, GOLD), (1.80, .10, GOLD), (1.72, .20, GOLD)], 24, cap=False)
    m.crystal(0, .3, 0, 1.05, 8.8, "ff9a6a", "fff2c0", .80, (.02, 0), 7); [m.crystal(math.sin(a) * .95, .3, math.cos(a) * .95, r, h, c, "fff0d0", .75, (math.sin(a) * l, math.cos(a) * l), 6, a * 40) for a, r, h, l, c in ((.4, .52, 5.4, .13, "ff8aa0"), (1.6, .42, 3.6, .22, "ffb05a"), (2.7, .50, 4.7, .15, "ff9a80"), (3.8, .40, 3.0, .28, "ffc86a"), (5.0, .54, 5.0, .14, "ff86b0"), (5.8, .30, 2.2, .40, "ffb05a"))]
    m.light(0, 3.4, 0, "glow", "ffc890", 24, 1.7); sr(m, 0, 0, 2.55, -.8, .5); sr(m, 0, 0, 1.55, .5, 7)
