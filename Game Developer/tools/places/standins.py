"""The stand-ins, 1: what all recipes use, and the props. 2: towns.py, 3: wilds.py; make.py writes them. Every building and prop of Percy, AD's names.md and of docs/town-ids.md in its right size and its place's colours, and what is solid of it. Owner: Chuck.
    python tools/places/make.py            all: game/world/places/standin/<id>.glb and game/world/places/kit.json
    python tools/places/make.py aurenhal   only ids with that word in them (kit.json is mended, not made anew)
A model of Percy's in game/models/<id>.glb is taken instead of the stand-in by itself (Places); the solids of kit.json stay, so his must keep the size and the way through.
Solids, in the model's own metres: ["b", x, z, yaw, half x, half z, y0, y1] a box, its top can be stood on; ["r", x, z, r, y0, y1] a round; ["s", x, z, yaw, half x, half z, y0, y1] a slope that rises from y0 at its +z end to y1 at its -z end (yaw 0)."""
import json, math, os, sys
import numpy as np
from shapes import M, shade, mixc, lin

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "game", "world", "places"))
KIT = {}
GOLD, STONE = "e8b64a", "cfc6bb"


def K(ids, far=0):
    """far: how far off it is seen (m); 0: by its size."""
    def deco(fn):
        for i in (ids if isinstance(ids, (list, tuple)) else [ids]): KIT[i] = (fn, far)
        return fn
    return deco


def sb(m, x, z, hw, hd, y0, y1, yaw=0): m.solids.append(["b", x, z, yaw, hw, hd, y0, y1])
def sr(m, x, z, r, y0, y1): m.solids.append(["r", x, z, r, y0, y1])
def ss(m, x, z, hw, hd, y0, y1, yaw=0): m.solids.append(["s", x, z, yaw, hw, hd, y0, y1])
def V(i): return ord(i[-1]) - 97 if len(i) > 2 and i[-2] == "_" and i[-1].isalpha() else 0


# ---------------------------------------------------------------- a house of any people
CITY = dict(wall="f8efe6", wall2="f1dfd6", roof="1fb0ae", trim=GOLD, stone="d9cfd6", door="3f6fae", glass=("ffe2a0", .5))
MILL = dict(wall="fbf4e4", wall2="f3e6cc", roof="86b84a", trim="5b8fd6", stone="c9bfae", door="4f86d6", glass=("ffd98a", .5))
ROOFS = ["1fb0ae", "2a9fc0", "28b89a", "1f9fb8", "35b6c6", "1aa39a"]


def house(m, w, d, h, st, doorx=0., floors=2, along="z", roof=None, chimney=1, balcony=False, jetty=0., flowers=False, swoop=.32, seed=0, wins=None, roofh=None, solid=True, back=True):
    g = np.random.default_rng(seed + 5); rc = roof or st["roof"]
    rh = roofh or h * .46; wh = h - rh; fh = wh / floors
    m.box(0, -1.6, 0, w + .3, 2.0, d + .3, st["stone"], bev=.08)
    m.box(0, .3, 0, w, fh - .3 + (.0 if floors > 1 else 0), d, st["wall"], taper=.06)
    if floors > 1:
        m.box(0, fh - .12, 0, w + jetty * 2 + .2, .26, d + jetty * 2 + .2, st["trim"] if st["trim"] != GOLD else st["stone"], bev=.05)
        m.box(0, fh, 0, w + jetty * 2, wh - fh, d + jetty * 2, st["wall2"], taper=.05)
    W, D = w + jetty * 2, d + jetty * 2
    for sx in (-1, 1):
        for sz in (-1, 1): m.box(sx * (w / 2 - .1), .3, sz * (d / 2 - .1), .5, wh - .3, .5, st["stone"], taper=.05)
    if along == "z": m.gable(W, D, rh, rc, y=wh - .06, over=.65, swoop=swoop, gable=st["wall2"], ridge=st["trim"])
    elif along == "x": m.gable(D, W, rh, rc, y=wh - .06, over=.65, swoop=swoop, gable=st["wall2"], ridge=st["trim"], yaw=90)
    else: m.hip(W, D, rh, rc, y=wh - .06, over=.65, swoop=swoop, ridge=.3); m.ball(0, h + .05, 0, .22, st["trim"], 7)
    if along in "xz":
        L = (D if along == "z" else W) / 2 + .7
        for s in (-1, 1):
            q = (0, s * L) if along == "z" else (s * L, 0); m.ball(q[0], h + .12, q[1], .2, st["trim"], 7); m.lathe(q[0], h + .2, q[1], [(.1, 0, st["trim"]), (.015, .7, st["trim"])], 6)
    m.door(doorx, .3, d / 2 + .02, 1.35, 2.5, st["door"], st["stone"], steps=1, stone=st["stone"])
    ww, wv = 1.0, min(1.7, fh * .5)
    for f in range(floors):
        y = .3 + f * fh + fh * .30; dd = D if f else d; W0 = W if f else w
        n = max(1, int((W0 - 1.2) // 2.1))
        for i in range(n):
            x = (i - (n - 1) / 2) * (W0 - 1.4) / max(1, n) * 1.05
            if f == 0 and abs(x - doorx) < 1.5: continue
            m.window(x, y, dd / 2 - .02, ww, wv, st["trim"], st["glass"], sill=st["stone"])
            if flowers or g.random() < .3: flowerbox(m, x, y - .1, dd / 2 + .25)
            if back: m.window(-x, y, -dd / 2 + .02, ww, wv, st["trim"], st["glass"], yaw=180)
        n = max(1, int((dd - 1.4) // 2.8))
        for s in (-1, 1):
            for i in range(n):
                z = (i - (n - 1) / 2) * (dd - 1.4) / max(1, n); m.window(s * (W0 / 2 - .03), y, z, ww, wv, st["trim"], st["glass"], yaw=90 * s)
    if along == "z" and rh > 3: m.window(0, wh + rh * .18, D / 2 - .03, .9, 1.4, st["trim"], st["glass"])
    if balcony:
        y = fh; m.box(0, y - .1, D / 2 + .7, min(4., w * .6), .2, 1.5, st["stone"], bev=.05)
        for i in range(7): m.lathe((i - 3) * min(4., w * .6) / 6.6, y + .1, D / 2 + 1.36, [(.07, 0, st["wall"]), (.11, .3, st["wall"]), (.06, .8, st["wall"])], 6)
        m.box(0, y + .88, D / 2 + 1.36, min(4., w * .6) + .1, .14, .2, st["trim"], bev=.03); flowerbox(m, 0, y + .95, D / 2 + 1.4, 2.2)
    if chimney:
        s = 1 if g.random() < .5 else -1; m.box(s * w * .28, wh + rh * .25, -d * .22, .9, rh * .95, .9, st["stone"], taper=.05); m.box(s * w * .28, wh + rh * 1.18, -d * .22, 1.1, .25, 1.1, st["trim"], bev=.05)
    if solid: sb(m, 0, 0, w / 2 + .1, d / 2 + .1, -1.6, h * .8)


def flowerbox(m, x, y, z, w=1.2):
    m.box(x, y - .3, z, w, .28, .34, "a9774d", bev=.03)
    g = np.random.default_rng(int(abs(x * 91 + y * 37 + z * 13)) + 1)
    for i in range(int(w * 5)): m.ball(x + (g.random() - .5) * w * .95, y + .04 + g.random() * .16, z + (g.random() - .4) * .3, .10 + g.random() * .06, ["f47fb0", "fff3e6", "ffd34d", "ff8a6a", "6fae4a", "7cc24f"][g.integers(6)], 5)


def flowers_on_roof(m, w, d, rh, y, over=.65, n=60, seed=0, cols=("f58ab8", "fff6e8", "ffd75a", "ff9a7a", "b58af0")):
    g = np.random.default_rng(seed)
    for i in range(n):
        t = g.random() ** 1.2 * .93; s = 1 if i % 2 else -1; X = (w / 2 + over) * (1 - t); Y = -over * .55 + (rh + over * .55) * (t + .3 * (t * t - t)); z = (g.random() - .5) * (d + 1.0); r = .13 + g.random() * .17
        c = cols[g.integers(len(cols))] if g.random() < .7 else ["9fcf5a", "6fae44"][g.integers(2)]
        m.ball(s * X, y + Y + .18, z, r, c, 5, sy=.7)


def posts(m, xs, zs, h, c, r=.16, y=0):
    for x in xs:
        for z in zs: m.lathe(x, y, z, [(r * 1.2, -.8, shade(c, -.2)), (r, .2, c), (r * .85, h, c)], 7)


def tower(m, r, h, wall, trim, seg=16, foot=1.6, bat=.12, bands=2, glass=("ffe2a0", .5), slits=6):
    m.lathe(0, 0, 0, [(r * (1 + bat), -foot, shade(wall, -.2)), (r * (1 + bat), .4, shade(wall, -.12)), (r * 1.02, h * .16, wall), (r * .94, h * .9, wall), (r * 1.08, h * .95, trim), (r * 1.1, h, trim)], seg)
    for i in range(bands): m.lathe(0, h * (.3 + .3 * i), 0, [(r * 1.0, 0, trim), (r * 1.05, .1, trim), (r * 1.05, .4, trim), (r * .98, .5, trim)], seg, cap=False)
    for i in range(slits):
        a = 360 / slits * i * 1.0 + 20 * (i % 2); y = h * (.2 + .6 * ((i * .382) % 1)); q = r * (1.0 - .06 * y / h); m.window(math.sin(math.radians(a)) * (q - .04), y, math.cos(math.radians(a)) * (q - .04), .7, 1.6, trim, glass, yaw=a, bars=False)


# ---------------------------------------------------------------- props
WOOD, DARK, IRON, ROPE = "b98552", "7b5236", "5d6275", "d9bd86"


@K(["props/barrel_a", "props/barrel_b"])
def _(m, i):
    c = "b67c48" if V(i) == 0 else "8f6a4c"
    m.lathe(0, 0, 0, [(.29, 0, c), (.37, .28, shade(c, .1)), (.39, .5, shade(c, .12)), (.37, .72, shade(c, .06)), (.30, 1.0, c), (.27, .97, shade(c, -.2))], 12)
    for y in (.14, .72): m.lathe(0, y, 0, [(.36, 0, IRON), (.395, .02, IRON), (.395, .1, IRON), (.36, .12, IRON)], 12, cap=False)
    sr(m, 0, 0, .38, 0, 1.0)


@K(["props/crate_a", "props/crate_b"])
def _(m, i):
    c = "c2925c" if V(i) == 0 else "a57c5a"; m.box(0, 0, 0, .74, .78, .74, c, bev=.03)
    for sx in (-1, 1):
        for sz in (-1, 1): m.box(sx * .36, 0, sz * .36, .14, .82, .14, shade(c, -.25), bev=.02)
    for s in (-1, 1): m.box(0, .02, s * .38, .8, .12, .06, shade(c, -.2), bev=.01); m.box(0, .68, s * .38, .8, .12, .06, shade(c, -.2), bev=.01); m.box(s * .38, .68, 0, .06, .12, .8, shade(c, -.2), bev=.01)
    sb(m, 0, 0, .42, .42, 0, .82)


@K("props/sack_a")
def _(m, i): m.lathe(0, 0, 0, [(.26, 0, "cdb083"), (.36, .15, "dcc294"), (.33, .45, "dcc294"), (.13, .66, "c4a676"), (.19, .8, "e6cf9f")], 9); sr(m, 0, 0, .33, 0, .7)


@K("props/basket_a")
def _(m, i):
    m.lathe(0, 0, 0, [(.24, 0, "a8794a"), (.34, .32, "c79a62"), (.36, .36, "8f6238"), (.30, .34, "8f6238")], 10, cap=False)
    for k in range(8): m.ball(math.sin(k * 2.4) * .18 * (k > 0), .36 + .05 * (k == 0), math.cos(k * 2.4) * .18 * (k > 0), .10, ["e8483a", "f2a33a", "9fcb45"][k % 3], 6)


@K("props/chest_a")
def _(m, i):
    m.box(0, 0, 0, 1.0, .46, .62, "9a5f3a", bev=.03); m.box(0, .44, 0, .94, .03, .56, ("ffe08a", .8), bev=.005)
    m.part = "lid"; m.on(0, .47, -.3); m.box(0, 0, .3, 1.02, .28, .64, "a86a40", bev=.1)
    for x in (-.36, 0, .36): m.box(x, -.0, .3, .1, .31, .68, GOLD if x == 0 else IRON, bev=.03)
    m.on(); m.part = "body"; sb(m, 0, 0, .52, .34, 0, .78)


@K("props/waystone", 500)
def _(m, i):
    m.lathe(0, 0, 0, [(1.7, -.5, "b6aebe"), (1.7, .1, "d9d1da"), (1.55, .22, "e8e0e6")], 18); m.lathe(0, .2, 0, [(1.2, 0, "c4bccb"), (1.15, .16, "efe8ee")], 18)
    for k in range(9): a = k * 40; m.box(math.sin(math.radians(a)) * 1.36, .21, math.cos(math.radians(a)) * 1.36, .12, .03, .28, ("5ff0e4", .95), yaw=a, bev=.005)
    m.box(-.42, .3, 0, .62, 2.6, .5, "cfc7d2", taper=.09); m.box(.46, .3, .02, .55, 2.0, .48, "c3bac8", taper=.1); m.crystal(0, .4, .05, .34, 3.2, "2fc9c9", "b8fff4", .85, sides=6)
    m.box(-.42, 1.3, .24, .22, .5, .06, ("5ff0e4", .95), bev=.01); sr(m, 0, 0, .95, 0, 3.6); m.solids.append(["r", 0, 0, 1.6, -.5, .22])


@K("props/quest_board")
def _(m, i):
    for x in (-.95, .95): m.box(x, -.5, 0, .18, 2.7, .18, DARK)
    m.box(0, .8, 0, 1.8, 1.15, .1, "c69a64", bev=.02); m.gable(.5, 2.2, .5, "7f5a86", y=2.1, over=.2, rows=3, yaw=90)
    for k, (x, y, c) in enumerate([(-.6, 1.4, "fff3d6"), (-.1, 1.2, "ffe9c0"), (.45, 1.45, "fff6e0"), (.55, .95, "f7e2ba"), (-.55, .92, "ffefcf")]): m.box(x, y, .07, .38, .42, .02, c, bev=.004)
    m.ball(-.1, 1.27, .1, .06, "ffb52e", 6); sb(m, 0, 0, 1.0, .15, 0, 2.3)


@K("props/signpost")
def _(m, i): m.lathe(0, 0, 0, [(.15, -.6, DARK), (.12, .1, WOOD), (.10, 2.9, WOOD), (.2, 2.95, "7f5a86"), (.02, 3.25, "7f5a86")], 8); sr(m, 0, 0, .15, 0, 3)


@K("props/sign_arm")
def _(m, i): m.prism([(.05, -.17), (1.25, -.17), (1.5, 0), (1.25, .17), (.05, .17)], -.045, .045, "d8b07a"); m.box(.12, -.2, 0, .08, .4, .12, IRON, bev=.01)


@K("props/sign_a")
def _(m, i): m.on(0, 0, 0); m.lathe(0, 0, 0, [(.12, -.5, DARK), (.1, 2.1, WOOD), (.02, 2.25, WOOD)], 7); m.box(0, 1.35, .1, 1.3, .6, .08, "d8b07a", bev=.02); sr(m, 0, 0, .15, 0, 2.2)


@K("props/milestone")
def _(m, i): m.box(0, -.4, 0, .56, 1.45, .4, "bdb6c2", taper=.08, bev=.16); m.box(0, .55, .17, .16, .3, .05, ("5ff0e4", .95), bev=.01); sr(m, 0, 0, .3, 0, 1)


@K("props/torch_a")
def _(m, i): m.lathe(0, 0, 0, [(.08, -.5, DARK), (.06, 1.5, WOOD), (.13, 1.6, IRON), (.16, 1.85, IRON), (.12, 1.86, ("ff9a3a", .9))], 7); sr(m, 0, 0, .12, 0, 1.9)


def lantern(m, x, y, z, c=("ffc15a", .95), s=1., frame=DARK):
    m.lathe(x, y - .62 * s, z, [(.10 * s, 0, frame), (.15 * s, .04 * s, frame), (.17 * s, .1 * s, c), (.19 * s, .25 * s, c), (.15 * s, .4 * s, c), (.2 * s, .42 * s, frame), (.03 * s, .56 * s, frame), (.02 * s, .62 * s, frame)], 8)


@K("props/lantern_a")
def _(m, i): lantern(m, 0, 0, 0)


@K(["props/lamp_a", "town/millbrook/lamp"], 260)
def _(m, i):
    m.lathe(0, 0, 0, [(.2, -.5, STONE), (.2, .15, STONE), (.09, .25, DARK), (.07, 2.7, DARK)], 8); m.tube([(0, 2.6, 0), (0, 3.0, .05), (0, 3.2, .3), (0, 3.12, .6), (0, 2.98, .62)], .05, DARK, 6); lantern(m, 0, 2.98, .62, s=1.1); sr(m, 0, 0, .18, 0, 3)


@K("props/campfire_a")
def _(m, i):
    for k in range(9): a = k * .698; m.rock(math.sin(a) * .72, 0, math.cos(a) * .72, .36, .26, .34, "a49da8", seed=k, seg=6)
    for k in range(4): a = k * .8; m.tube([(math.sin(a) * .5, .05, math.cos(a) * .5), (-math.sin(a) * .28, .42, -math.cos(a) * .28)], .075, "6b4632", 6)
    m.ball(0, .08, 0, .36, ("ff7a2a", .9), 8, sy=.35); sr(m, 0, 0, .7, 0, .35)


@K(["props/brazier_a"])
def _(m, i):
    for k in range(3): a = k * 2.094; m.tube([(math.sin(a) * .42, 0, math.cos(a) * .42), (math.sin(a) * .2, .85, math.cos(a) * .2)], .04, IRON, 5)
    m.lathe(0, .8, 0, [(.16, 0, IRON), (.42, .3, IRON), (.44, .36, IRON), (.38, .33, ("ff8a30", .95))], 10); sr(m, 0, 0, .4, 0, 1.2)


@K("props/bench_a")
def _(m, i):
    m.box(0, .42, 0, 1.6, .09, .44, WOOD, bev=.02); m.box(0, .72, -.24, 1.6, .22, .06, WOOD, bev=.02)
    for x in (-.65, .65): m.box(x, -.2, 0, .12, .64, .42, DARK, bev=.02); m.box(x, .4, -.24, .1, .55, .08, DARK, bev=.02)
    sb(m, 0, 0, .8, .26, 0, .5)


@K("props/table_a")
def _(m, i):
    m.box(0, .72, 0, 1.9, .1, .95, "c08d58", bev=.03)
    for x in (-.75, .75): m.box(x, -.1, 0, .14, .82, .7, DARK, bev=.02)
    m.lathe(-.4, .82, .1, [(.16, 0, "e9ddc8"), (.22, .06, "fff6e6")], 9); m.ball(-.4, .92, .1, .12, "e0a050", 7, sy=.6); m.lathe(.35, .82, -.1, [(.07, 0, "8fa3b8"), (.08, .2, "b8c8d6")], 7); sb(m, 0, 0, .95, .48, 0, .82)


@K("props/stool_a")
def _(m, i): m.lathe(0, 0, 0, [(.2, .40, "c08d58"), (.21, .46, "d09d68")], 10); posts(m, (-.1, .1), (-.1, .1), .42, DARK, .03); sr(m, 0, 0, .2, 0, .45)


@K("props/bed_a")
def _(m, i): m.box(0, .12, 0, 1.0, .25, 2.0, "a5713f", bev=.03); m.box(0, .34, .15, .92, .16, 1.6, "6f9fd8", bev=.06); m.box(0, .36, -.75, .7, .16, .35, "fff6ea", bev=.07); m.box(0, 0, -1.0, 1.1, .95, .1, "a5713f", bev=.04); sb(m, 0, 0, .52, 1.02, 0, .5)


@K("props/bookshelf_a")
def _(m, i):
    m.box(0, 0, -.15, 1.3, 2.0, .06, "8a5a3a", bev=.01)
    for x in (-.66, .66): m.box(x, 0, 0, .08, 2.0, .36, "8a5a3a", bev=.02)
    g = np.random.default_rng(3)
    for y in (.02, .5, .98, 1.46, 1.94):
        m.box(0, y, 0, 1.3, .06, .36, "a5713f", bev=.01)
        if y < 1.9:
            x = -.58
            while x < .52: w = .05 + g.random() * .06; m.box(x + w / 2, y + .06, .02, w, .28 + g.random() * .1, .24, ["c4453a", "3f6fae", "e0a83a", "4f9a6a", "7f5aa6"][g.integers(5)], bev=.008); x += w + .008
    sb(m, 0, 0, .7, .2, 0, 2)


@K("props/cauldron_a")
def _(m, i):
    for k in range(3): a = k * 2.094; m.tube([(math.sin(a) * .7, 0, math.cos(a) * .7), (0, 1.8, 0)], .035, DARK, 5)
    m.lathe(0, .42, 0, [(.12, 0, "3d4150"), (.42, .15, "4a4f60"), (.46, .38, "4a4f60"), (.38, .55, "3d4150"), (.42, .6, "5a6072"), (.34, .56, ("9fe06a", .5))], 12); m.tube([(0, 1.75, 0), (0, 1.0, 0)], .015, IRON, 4)
    for k in range(5): a = k * 1.256; m.rock(math.sin(a) * .5, 0, math.cos(a) * .5, .3, .2, .3, "a49da8", seed=k, seg=6)
    m.ball(0, .1, 0, .28, ("ff7a2a", .9), 7, sy=.4); sr(m, 0, 0, .6, 0, 1.0)


@K(["props/anvil_a", "town/anvilrest/anvil"])
def _(m, i): m.lathe(0, 0, 0, [(.32, 0, DARK), (.28, .5, "9a7148"), (.28, .52, "d0a878")], 10); m.box(0, .52, 0, .3, .18, .22, "555b6e", bev=.03); m.prism([(-.3, .7), (.28, .7), (.52, .86), (.28, .92), (-.34, .92)], -.12, .12, "707890"); sr(m, 0, 0, .4, 0, .92)


@K("props/weapon_rack_a")
def _(m, i):
    for x in (-.85, .85): m.box(x, -.2, 0, .14, 1.7, .14, DARK); m.box(x, 0, .1, .14, .1, .6, DARK, bev=.02)
    for y in (.4, 1.2): m.box(0, y, 0, 1.8, .1, .1, WOOD, bev=.02)
    for k, x in enumerate((-.55, -.2, .15, .5)): m.box(x, .25, .12, .08, 1.2 + .15 * (k % 2), .03, "c8d2e0", bev=.01); m.box(x, .45, .12, .28, .06, .06, GOLD, bev=.01)
    sb(m, 0, 0, .95, .25, 0, 1.5)


@K("props/armour_stand_a")
def _(m, i): m.lathe(0, 0, 0, [(.25, 0, DARK), (.06, .1, WOOD), (.05, .9, WOOD)], 8); m.lathe(0, .8, 0, [(.2, 0, "8f9ab0"), (.27, .3, "b8c4d6"), (.3, .5, "c8d4e4"), (.12, .62, "9aa6bc")], 10, ry=.7); m.ball(0, 1.6, 0, .15, "b8c4d6", 9, sy=1.2); [m.ball(s * .32, 1.32, 0, .13, "c8d4e4", 8) for s in (-1, 1)]; sr(m, 0, 0, .3, 0, 1.7)


def wheel(m, x, y, z, r, c=DARK, yaw=0, w=.1):
    k = m.T.copy(); m.T = k @ M().on(x, y, z, yaw, 1, 0, 90).T
    m.lathe(0, -w / 2, 0, [(r - .09, 0, c), (r, 0, c), (r, w, c), (r - .09, w, c), (r - .09, 0, c)], 14, cap=False); m.lathe(0, -w, 0, [(.09, 0, IRON), (.09, 2 * w, IRON)], 8)
    for a in range(0, 180, 45): m.box(0, -.03, 0, 2 * r - .1, .06, .07, WOOD, yaw=a, bev=.01)
    m.T = k


@K("props/cart_a")
def _(m, i):
    m.box(0, .62, 0, 1.2, .1, 2.0, WOOD, bev=.02)
    for s in (-1, 1): m.box(s * .6, .7, 0, .07, .42, 2.0, "c9975e", bev=.02); wheel(m, s * .74, .5, .1, .5); m.tube([(s * .5, .66, 1.0), (s * .42, .55, 2.0)], .045, DARK, 5)
    m.box(0, .7, -.98, 1.2, .42, .07, "c9975e", bev=.02); m.ball(0, .85, -.1, .6, "f0cf6a", 9, sy=.5, sz=1.4); [m.ball(x, 1.12, z, .2, "f08a2e", 8, sy=.8) for x, z in ((-.2, .4), (.22, .1), (0, -.4))]; sb(m, 0, 0, .8, 1.05, 0, 1.1)


@K(["props/hay_a", "town/millbrook/haystack"])
def _(m, i): s = 1. if "stack" in i else .6; m.lathe(0, 0, 0, [(1.25 * s, -.1, "d3a63f"), (1.35 * s, .6 * s, "ecc65a"), (1.0 * s, 1.6 * s, "f3d46f"), (.35 * s, 2.4 * s, "f7df8a"), (.02, 2.6 * s, "f7df8a")], 11, smooth=False); sr(m, 0, 0, 1.2 * s, 0, 1.8 * s)


@K(["props/pot_a", "props/pot_b", "props/pot_c", "town/saffra/pots", "town/tombs/jar_a", "town/tombs/jar_b"])
def _(m, i):
    c = {"props/pot_a": "cf7a4a", "props/pot_b": "e0a878", "props/pot_c": "5f8fc0", "town/tombs/jar_a": "e0c08a", "town/tombs/jar_b": "3f78c8"}.get(i, "e07a50")
    def pot(x, z, s, c): m.lathe(x, 0, z, [(.16 * s, 0, shade(c, -.1)), (.3 * s, .25 * s, c), (.28 * s, .5 * s, shade(c, .1)), (.14 * s, .68 * s, c), (.19 * s, .78 * s, shade(c, .15)), (.12 * s, .74 * s, "4a3550")], 10)
    if i.endswith("pots"): pot(-.4, 0, 1.2, "e07a50"); pot(.35, .15, .9, "f2dcb0"); pot(.05, -.4, 1.0, "3fa8b8"); sr(m, 0, -.1, .7, 0, .8)
    else: s = 1.6 if "jar" in i else 1; pot(0, 0, s, c); sr(m, 0, 0, .3 * s, 0, .7 * s)


BANNERS = {"props": ("8a5a3a", "ffffff", GOLD), "hearthglade": ("8a5a3a", "6fae44", "fff0c8"), "anvilrest": ("6b6078", "a32638", GOLD), "aurenhal": (GOLD, "1fb6b4", "fff6e0"), "lastlight": ("6a7088", "2b3160", "9ff0f0"), "evernight": ("33304e", "3a2468", "c8b8ff")}


@K(["props/banner_a", "town/hearthglade/banner", "town/anvilrest/banner", "town/aurenhal/banner", "town/lastlight/banner", "town/evernight/banner"], 260)
def _(m, i):
    pole, c, mark = BANNERS[i.split("/")[1] if i.startswith("town") else "props"]; h = {"anvilrest": 5, "aurenhal": 6, "evernight": 7}.get(i.split("/")[1], 3.4); w = h * .27
    m.lathe(0, 0, 0, [(.14, -.6, pole), (.08, .2, pole), (.07, h, pole), (.16, h + .05, GOLD), (.02, h + .4, GOLD)], 8); m.tube([(-.1, h * .93, 0), (w + .15, h * .93, 0)], .045, pole, 6)
    m.cloth(lambda u, v: (.08 + u * w, h * .92 - v * h * .62 - (.16 * h * abs(u - .5) * -1 * v ** 6) - .0, .06 * math.sin(v * 5 + u * 2)), 5, 8, c); k = m.part; m.part = "cloth"
    m.raw([(.08 + w * .5, h * .72, .1), (.08 + w * .2, h * .58, .1), (.08 + w * .5, h * .42, .1), (.08 + w * .8, h * .58, .1)], [(0, 1, 2), (0, 2, 3)], mark, uv=[(.35, 0), (.5, 0), (.75, 0), (.5, 0)]); m.part = k; sr(m, 0, 0, .15, 0, h)


@K("props/rug_a")
def _(m, i): m.box(0, 0, 0, 2.4, .035, 1.5, "c4453a", bev=.01); m.box(0, .02, 0, 2.0, .025, 1.1, "ffd98a", bev=.005); m.box(0, .03, 0, 1.6, .025, .75, "3f78a8", bev=.005)


@K(["props/fish_rack_a", "town/gullsrest/net_rack", "town/stiltmere/net_rack", "town/emberhall/fur_rack", "town/hearthglade/herb_rack", "props/laundry"])
def _(m, i):
    L = 2.0 if "laundry" in i else 1.15
    for x in (-L, L): m.tube([(x, -.3, .22), (x, 1.9, 0)], .05, DARK, 5); m.tube([(x, -.3, -.22), (x, 1.9, 0)], .05, DARK, 5)
    m.tube([(-L - .1, 1.85, 0), (0, 1.8 if "laundry" not in i else 1.68, 0), (L + .1, 1.85, 0)], .035 if "laundry" not in i else .015, WOOD, 5)
    if "fish" in i: [m.ball(x, 1.45, 0, .1, ["8fb0c8", "c8a0a8"][k % 2], 7, sy=2.6, sx=.6) for k, x in enumerate(np.linspace(-.9, .9, 8))]
    elif "net" in i:
        m.cloth(lambda u, v: ((u - .5) * 2.1, 1.82 - v * 1.4 - .25 * math.sin(math.pi * u), .16 * v), 8, 5, "b8a884" if "gull" in i else "8a9a6a"); [m.ball(x, 1.0 + .2 * (k % 3), .16, .13, (["5fd0c8", "f0a050", "8ad06a"][k % 3], .3), 7) for k, x in enumerate((-.8, -.3, .2, .75))]
    elif "fur" in i: [m.cloth(lambda u, v, q=q: (q + (u - .5) * (.9 - .3 * abs(v - .5)), 1.8 - v * 1.4, .05), 3, 4, c, part=None) for q, c in ((-.6, "b58a60"), (.5, "e8e0d8"))]
    elif "herb" in i: [m.lathe(x, 1.15, 0, [(.12, 0, c), (.16, .3, shade(c, -.1)), (.03, .6, "a88a58")], 6, smooth=False) for x, c in zip(np.linspace(-.9, .9, 6), ("7cb84a", "b58af0", "f0b0c8", "a8c85a", "f0d060", "8a6ad0"))]
    else: [m.cloth(lambda u, v, q=q, w=w, h=h: (q + (u - .5) * w, 1.74 - v * h, .03), 3, 4, c) for q, w, h, c in ((-1.4, .9, 1.2, "ffffff"), (-.4, .7, .8, "f58a7a"), (.45, .75, .9, "8fc8f0"), (1.4, .95, 1.25, "fff0c8"))]
    sb(m, 0, 0, L, .15, 0, 1.9)


@K("props/woodpile_a")
def _(m, i):
    for x in (-1.1, 1.1): m.box(x, -.3, 0, .12, 1.5, .7, DARK, bev=.02)
    for r in range(5):
        for k in range(8 - r % 2):
            m.on(-.95 + k * .27 + .13 * (r % 2), .13 + r * .23, 0, 0, 1, 90); m.lathe(0, -.38, 0, [(.125, 0, "e8c48c"), (.13, .02, "9a6c44"), (.13, .74, "9a6c44"), (.125, .76, "e8c48c")], 7)
    m.on(); sb(m, 0, 0, 1.15, .4, 0, 1.2)


@K("props/target_a")
def _(m, i):
    m.on(0, 1.1, 0, 0, 1, 82)
    for r, c, y in ((.62, "e8c878", 0), (.5, "f6f0e2", .13), (.36, "3f88c8", .14), (.22, "e0483a", .15), (.09, "ffd84a", .16)): m.lathe(0, y - .0, 0, [(r, 0 if y == 0 else -.01, c), (r, .12 if y == 0 else .005, c)], 16)
    m.on(); [m.tube([(s * .5, 0, .1), (0, 1.7, -.05)], .05, DARK, 5) for s in (-1, 1)]; m.tube([(0, 0, -.7), (0, 1.6, -.05)], .05, DARK, 5); sb(m, 0, 0, .6, .25, 0, 1.7)


@K("props/dummy_a")
def _(m, i): m.lathe(0, 0, 0, [(.08, -.5, DARK), (.07, .7, WOOD)], 7); m.lathe(0, .6, 0, [(.2, 0, "d9b05a"), (.28, .3, "ecc873"), (.3, .6, "ecc873"), (.12, .78, "c99a48")], 9); m.ball(0, 1.58, 0, .19, "f0d088", 9); m.tube([(-.6, 1.28, 0), (.6, 1.28, 0)], .075, "d9b05a", 7); m.on(-.5, 1.05, .2, 0, 1, 90); m.lathe(0, 0, 0, [(.32, 0, "a32638"), (.3, .05, "e0483a"), (.08, .1, GOLD)], 12); m.on(); sr(m, 0, 0, .35, 0, 1.8)


@K("props/beehive_a")
def _(m, i): m.box(0, 0, 0, .7, .4, .6, DARK, bev=.03); m.lathe(0, .4, 0, [(.36, 0, "e0b050"), (.42, .2, "f0c868"), (.36, .5, "f0c868"), (.2, .72, "f7d880"), (.02, .8, "f7d880")], 10, smooth=False); m.ball(0, .55, .38, .07, "4a3020", 6); sr(m, 0, 0, .42, 0, 1.2)


@K("props/book_stand_a")
def _(m, i): m.lathe(0, 0, 0, [(.28, 0, DARK), (.07, .1, WOOD), (.07, .95, WOOD)], 8); m.on(0, 1.0, 0, 0, 1, 28); m.box(0, 0, 0, .62, .05, .44, WOOD, bev=.01); [m.box(s * .15, .05, 0, .28, .06, .38, ("fff6d8", .35), bev=.02) for s in (-1, 1)]; m.on(); sr(m, 0, 0, .3, 0, 1.1)


@K(["props/coins_a", "town/tombs/gold_heap_a", "town/blackwake/treasure"])
def _(m, i):
    s = 1 if "coins" in i else 5; m.lathe(0, 0, 0, [(.3 * s, 0, ("e8a82e", .15)), (.2 * s, .12 * s, ("ffd24a", .3)), (.05 * s, .22 * s, ("ffe488", .4))], 11, smooth=False)
    if s > 1: [m.box(math.sin(k * 2.2) * s * .2, .06 * s, math.cos(k * 2.2) * s * .2, .3, .18, .3, ["ffd24a", "5fd0e0", "e0483a"][k % 3], yaw=k * 40, bev=.05) for k in range(6)]; sr(m, 0, 0, .2 * s, 0, .8)
    if "treasure" in i: m.box(.9, 0, .5, 1.0, .5, .65, "8a5434", yaw=-25); m.box(-.9, 0, .3, 1.0, .5, .65, "8a5434", yaw=30); m.box(-.9, .5, .3, .9, .08, .55, ("ffd24a", .5), yaw=30)


@K(["props/bone_pile_a", "props/skull_pike_a"])
def _(m, i):
    def skull(x, y, z, s): m.ball(x, y + .2 * s, z, .2 * s, "f0e8d4", 9); m.box(x, y - .02 * s, z + .1 * s, .22 * s, .14 * s, .2 * s, "e6dcc4", bev=.03 * s); [m.ball(x + q * .08 * s, y + .2 * s, z + .17 * s, .05 * s, "4a3a50", 6) for q in (-1, 1)]
    if "pike" in i: m.lathe(0, 0, 0, [(.07, -.5, DARK), (.05, 1.9, WOOD)], 6); skull(0, 1.45, .02, 1.1); [m.ball(s * .2, 1.4, 0, .07, "d0483a", 6, sy=2.4) for s in (-1, 1)]; sr(m, 0, 0, .12, 0, 2)
    else: [m.tube([(math.sin(k * 2.1) * .6, .08, math.cos(k * 1.3) * .5), (-math.sin(k * 1.4) * .5, .25 + .05 * k, math.cos(k * 2.6) * .4)], .055, "ece2cc", 5) for k in range(7)]; skull(.1, .25, .3, 1.2); skull(-.4, .05, .35, 1.)


@K("props/shrine", 260)
def _(m, i):
    m.box(0, -.6, 0, 1.6, .9, 1.3, "cfc6cf", bev=.08); m.box(0, .3, -.1, 1.1, .3, .9, "e4dce2", bev=.05); posts(m, (-.55, .55), (-.4, .3), 2.0, "b98f78", .07, .2); m.gable(1.3, 1.1, .8, "7f5a9a", y=2.15, over=.25, rows=4); m.crystal(0, .55, -.05, .2, 1.1, "38cfd0", "d0fff8", .9); m.crystal(.2, .55, 0, .09, .5, "b07af0", "f0d0ff", .85, (.3, 0))
    for x in (-.6, -.45, .55): m.lathe(x, .3, .5, [(.05, 0, "fff3dc"), (.05, .18, "fff3dc"), (.03, .19, ("ffc85a", .95)), (.005, .3, ("ffe09a", .98))], 6)
    [m.ball(x, .32, .62, .09, c, 5) for x, c in ((-.2, "f58ab8"), (0, "fff6e8"), (.2, "ffd75a"), (.35, "f58ab8"))]; sb(m, 0, 0, .8, .65, -.5, 2.2)


@K("props/forge")
def _(m, i):
    s = "9a92a4"; m.box(0, -.4, 0, 2.6, 1.3, 1.9, s, bev=.1); m.box(0, .9, 0, 2.0, .1, 1.3, ("ff7a26", .95), bev=.02); m.box(0, 1.0, -.75, 2.6, .9, .4, shade(s, -.1), bev=.06)
    for k in range(14): m.ball(math.sin(k * 2.4) * .8 * (k / 14) ** .5, 1.0, math.cos(k * 2.4) * .5 * (k / 14) ** .5, .13, ("ffb04a" if k % 3 else "5a4a50", .9 if k % 3 else 0), 5)
    m.lathe(0, 1.9, -.35, [(1.35, 0, "8a4a3a"), (1.2, .2, "a05a44"), (.5, .9, "8f86a0"), (.42, 2.6, "8f86a0"), (.52, 2.65, s)], 4, smooth=False); m.box(1.55, 0, .2, .5, .9, 1.0, WOOD, bev=.08); sb(m, 0, 0, 1.35, 1.0, 0, 3.0)


def deck(m, L, w, rise, c, rail, along=9, posts_=True, thick=.22, foot=6., boards=True, stone=None, rh=1.0, flat=0.):
    """A bridge's deck along z, an arch of `rise`; solid as boxes, each a small step."""
    f = lambda z: rise * (1 - (2 * z / L) ** 2)
    n = max(along, int(L / .55)) if boards else along * 2
    for k in range(n):
        z0, z1 = -L / 2 + L * k / n, -L / 2 + L * (k + 1) / n; z = (z0 + z1) / 2; p = math.degrees(math.atan2(f(z0) - f(z1), z1 - z0))
        t = m.T.copy(); m.T = t @ M().on(0, f(z), z, 0, 1, p).T; m.box(0, -thick, 0, w, thick, (z1 - z0) * (.94 if boards else 1.04), shade(c, .08 * math.sin(k * 2.7)), bev=.02 if boards else 0.001); m.T = t
    for s in (-1, 1):
        x = s * (w / 2 - .12)
        if rail == "wood":
            Z = np.linspace(-L / 2 + .15, L / 2 - .15, max(3, int(L / 2.2) + 1))
            for z in Z: m.box(x, f(z) - .3, z, .15, rh + .4, .15, shade(c, -.25), bev=.03)
            for y in (rh * .55, rh): m.tube([(x, f(z) + y, z) for z in np.linspace(-L / 2 + .1, L / 2 - .1, 12)], .055, shade(c, -.1), 6)
        elif rail == "rope":
            for y in (.35, .7, rh): m.tube([(x, f(z) + y, z) for z in np.linspace(-L / 2, L / 2, 14)], .03, ROPE, 5)
            for z in np.linspace(-L / 2, L / 2, int(L / 1.2) + 1): m.tube([(x, f(z), z), (x, f(z) + rh, z)], .02, ROPE, 4)
            for z in (-L / 2, L / 2): m.lathe(x, -.5, z, [(.13, 0, DARK), (.11, 1.9, WOOD), (.15, 1.95, WOOD)], 7)
        else:
            for k in range(along):
                z0, z1 = -L / 2 + L * k / along, -L / 2 + L * (k + 1) / along; z = (z0 + z1) / 2; p = math.degrees(math.atan2(f(z0) - f(z1), z1 - z0))
                t = m.T.copy(); m.T = t @ M().on(x * 1.0, f(z), z, 0, 1, p).T; m.box(0, -.3, 0, .42, rh + .3, (z1 - z0) * 1.03, stone or c, bev=.05); m.box(0, rh, 0, .56, .16, (z1 - z0) * 1.03, shade(stone or c, .2), bev=.05); m.T = t
        sb(m, x, 0, .14, L / 2, -.3, rise * .6 + rh) if rise < .9 and rail != "stone" else [sb(m, x, (-L / 2 + L * (k + .5) / 5), .2, L / 10, -.5, f(-L / 2 + L * (k + .5) / 5) + rh) for k in range(5)]
    # what one walks on
    if rise <= .05: sb(m, 0, 0, w / 2, L / 2, -thick - .1, 0)
    else:
        n = max(2, int(math.ceil(L / 1.1))); n = min(n, 24)
        for k in range(n):
            z0, z1 = -L / 2 + L * k / n, -L / 2 + L * (k + 1) / n
            if z1 <= .01: ss(m, 0, (z0 + z1) / 2, w / 2, (z1 - z0) / 2, f(z1), f(z0))
            else: ss(m, 0, (z0 + z1) / 2, w / 2, (z1 - z0) / 2, f(z1), f(z0))


def feet(m, L, w, c, n, foot, r=.18):
    for z in np.linspace(-L / 2 + .4, L / 2 - .4, n):
        for s in (-1, 1): m.lathe(s * (w / 2 - .25), -foot, z, [(r * 1.2, 0, shade(c, -.3)), (r, foot * .8, shade(c, -.1)), (r, foot, c)], 7)


def stone_span(m, L, w, rise, c, trim, foot, arches=1, rail=True, rh=1.0, posts_=None):
    f = lambda z: rise * (1 - (2 * z / L) ** 2); n = 12 * arches
    aw = L / arches; prof = [(-L / 2, -foot)]
    for a in range(arches):
        c0 = -L / 2 + aw * (a + .5); hw = aw * .38; top = min(-.55, f(c0) - .7) if rise < .1 else f(c0) - .75
        prof += [(c0 - hw, -foot)] + [(c0 - hw * math.cos(q), -foot * .55 + (top + foot * .55) * math.sin(q) ** .8) for q in np.linspace(0, math.pi, 13)] + [(c0 + hw, -foot)]
    prof += [(L / 2, -foot)] + [(z, f(z) - .02) for z in np.linspace(L / 2, -L / 2, 15)]
    t = m.T.copy(); m.T = t @ M().on(0, 0, 0, -90).T; m.prism([(p, q) for p, q in prof], -w / 2, w / 2, c); m.T = t
    deck(m, L, w - .5, rise, shade(c, -.08), "stone" if rail else "none", along=max(6, int(L / 2)), thick=.16, boards=False, stone=trim, rh=rh) if rail else deck(m, L, w - .5, rise, shade(c, -.08), "stone", along=max(6, int(L / 2)), thick=.16, boards=False, stone=trim, rh=.3)


@K("props/bridge_wood", 420)
def _(m, i): deck(m, 14, 4.4, .7, "c09060", "wood"); feet(m, 14, 4.4, DARK, 5, 6)


@K("props/bridge_stone", 420)
def _(m, i): stone_span(m, 20, 5.6, 1.4, "cfc6c0", "e2dad4", 7)


@K("props/footbridge", 260)
def _(m, i): deck(m, 8, 2.4, .7, "c99a68", "wood"); feet(m, 8, 2.4, DARK, 3, 3, .13)


@K("props/bunting", 160)
def _(m, i):
    f = lambda x: -.7 * (1 - (x / 3) ** 2); m.tube([(x, f(x), 0) for x in np.linspace(-3, 3, 13)], .018, ROPE, 4); m.part = "cloth"
    for k, x in enumerate(np.linspace(-2.7, 2.7, 13)): c = ["ff7a6a", "ffd24a", "3fc8c4", "ffffff", "b58af0"][k % 5]; T = [(x - .17, f(x), 0), (x + .17, f(x), 0), (x, f(x) - .42, .02)]; m.raw(T + T, [(0, 2, 1), (3, 4, 5)], c, uv=[(0, 0), (0, 0), (.6, 0)] * 2)
    m.part = "body"


@K(["town/hearthglade/lantern_string", "town/lanternroot/lantern_string"], 220)
def _(m, i):
    cols = [("ffb84a", .95), ("ffd98a", .95), ("ff8a5a", .95)] if "hearth" in i else [("3fe0d0", .95), ("f58ac8", .95), ("ffc05a", .95)]
    for x in (-4, 4): m.lathe(x, 0, 0, [(.13, -.5, DARK), (.09, .3, WOOD), (.07, 3.6, WOOD), (.12, 3.65, WOOD)], 7); sr(m, x, 0, .14, 0, 3.6)
    f = lambda x: 3.5 - .9 * (1 - (x / 4) ** 2); m.tube([(x, f(x), 0) for x in np.linspace(-4, 4, 15)], .02, ROPE, 4)
    for k, x in enumerate(np.linspace(-3.2, 3.2, 7)): lantern(m, x, f(x), 0, cols[k % 3], .8)


@K("props/wagon", 300)
def _(m, i):
    m.box(0, .8, 0, 1.7, .7, 3.6, "a8623c", bev=.05); m.box(0, 1.45, 0, 1.9, .1, 3.8, GOLD, bev=.02)
    for z in (-1.2, 1.2): [wheel(m, s * 1.0, .62, z, .62) for s in (-1, 1)]
    A = np.linspace(-.05, math.pi + .05, 11); m.raw([(math.cos(a) * 1.0, 1.5 + math.sin(a) * 1.25, z) for z in np.linspace(-1.8, 1.8, 7) for a in A], [q for r in range(6) for k in range(10) for q in ((r * 11 + k, (r + 1) * 11 + k, r * 11 + k + 1), (r * 11 + k + 1, (r + 1) * 11 + k, (r + 1) * 11 + k + 1))], np.array([lin("f7ead0" if r % 2 else "8fc4c8") for r in range(7) for a in A]), True)
    for z in (-1.75, 1.75): m.raw([(0, 1.5, z)] + [(math.cos(a) * .97, 1.5 + math.sin(a) * 1.2, z) for a in A], [q for k in range(1, 11) for q in ((0, k, k + 1), (0, k + 1, k))], "7a5a70")
    m.tube([(0, .7, 1.8), (0, .5, 3.4)], .06, DARK, 6); lantern(m, .85, 2.3, 1.95); sb(m, 0, 0, 1.1, 1.95, 0, 2.6)


@K("props/orb", 200)
def _(m, i): m.lathe(0, 0, 0, [(.36, 0, GOLD), (.12, .12, GOLD), (.09, .75, GOLD), (.26, .9, GOLD)], 10); m.ball(0, 1.22, 0, .36, ("8fe8f0", .85), 14, low="b07af0"); sr(m, 0, 0, .35, 0, 1.5)
