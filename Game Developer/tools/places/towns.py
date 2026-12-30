"""The stand-ins, 2: the hubs. Read standins.py first. Owner: Chuck."""
from standins import *


def door_glow(st): return st.get("glass")


# ---------------------------------------------------------------- Hearthglade: honey wood, cream cloth, leaf green
HG = dict(wood="c48a50", dark="80553a", cream="f8ecd0", leaf="74b544", moss="8fbf55")


def leafroof(m, r, h, y, c, n=11, x=0, z=0):
    """A round roof of large leaves."""
    for ring, (k, q) in enumerate(((1.0, 0), (.72, .32), (.42, .62))):
        for a in range(n - ring * 2):
            t = 2 * math.pi * (a + .5 * ring) / (n - ring * 2); s = shade(c, .10 * math.sin(a * 2.3 + ring) + .07 * ring); w = r * k * 2.6 / (n - ring * 2) * 1.5
            c0, s0 = math.cos(t), math.sin(t); P = lambda R, Y, S: (x + s0 * R + c0 * S, y + Y, z + c0 * R - s0 * S)
            A = [P(r * k * .15, h * min(1, q + .42), 0), P(r * k * .7, h * (q + .12), -w * .55), P(r * k * .72, h * (q + .2), 0), P(r * k * .7, h * (q + .12), w * .55), P(r * k * 1.16, h * (q - .1), 0)]
            m.raw(A, [(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3), (0, 2, 1), (0, 3, 2), (1, 2, 4), (2, 3, 4)], s)
    m.lathe(x, y + h * .93, z, [(.16, 0, shade(c, -.2)), (.1, .5, shade(c, -.1)), (.02, .9, shade(c, .2))], 7)


@K(["town/hearthglade/tent_a", "town/hearthglade/tent_b", "town/hearthglade/tent_c"], 260)
def _(m, i):
    c, c2 = [("f8ecd0", "8cc152"), ("f3e0b8", "e08a5a"), ("eef0d8", "5fae8a")][V(i)]
    m.tent(4.0, 4.2, 3.0, c, c2, 8); m.lathe(0, 2.6, 2.1, [(.07, 0, HG["wood"]), (.09, .4, HG["wood"]), (.02, .9, GOLD)], 6); m.lathe(0, 0, 2.05, [(.07, -.3, HG["wood"]), (.06, 2.9, HG["wood"])], 6); m.lathe(0, 0, -2.0, [(.07, -.3, HG["wood"]), (.06, 3.3, HG["wood"])], 6)
    m.box(.7, .1, -.5, .9, .3, 2.0, "8a5a3a"); m.box(.7, .38, -.5, .84, .14, 1.6, c2, bev=.05); m.box(-.4, .02, .3, 1.3, .04, 2.2, "c4453a", bev=.01); lantern(m, 0, 2.7, 1.2, s=.8)
    sb(m, 0, 0, 1.75, 2.0, 0, 2.4)      # shut: the eye behind the hero must not end inside


@K("town/hearthglade/bigtent", 400)
def _(m, i):
    n = 14
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; c = "f8ecd0" if k % 2 else "7cba4a"; mid = (a0 + a1) / 2
        if abs(mid - 2 * math.pi) > .5 and abs(mid) > .5: m.raw([(math.sin(a) * 3.9, y, math.cos(a) * 3.4) for a in (a0, a1) for y in (0, 2.3)], [(0, 2, 1), (1, 2, 3), (0, 1, 2), (1, 3, 2)], c)
        P = [[(math.sin(a) * r, y, math.cos(a) * r * .88) for a in (a0, a1)] for r, y in ((4.4, 2.1), (2.6, 3.0), (1.1, 4.1), (.05, 4.9))]
        for j in range(3): m.raw(P[j] + P[j + 1], [(0, 1, 2), (1, 3, 2), (0, 2, 1), (1, 2, 3)], shade(c, .06 * j))
        m.raw([(math.sin(a) * 4.4, 2.1, math.cos(a) * 4.4 * .88) for a in (a0, a1)] + [(math.sin(mid) * 4.45, 1.7, math.cos(mid) * 4.45 * .88)], [(0, 2, 1), (0, 1, 2)], shade(c, -.1))
    m.lathe(0, 0, 0, [(.12, 0, HG["wood"]), (.1, 5.2, HG["wood"]), (.16, 5.25, GOLD), (.02, 5.9, GOLD)], 8); m.cloth(lambda u, v: (.05 + v * 1.4, 5.75 - u * .5 * (1 - v), .08 * math.sin(v * 5)), 2, 5, "e0584a", part="cloth")
    m.box(0, .02, 0, 3.4, .04, 2.8, "3f78a8", bev=.01); m.box(0, .72, -.9, 2.0, .1, .9, HG["wood"]); lantern(m, .8, 2.6, 1.5); lantern(m, -.8, 2.6, 1.5)
    for k in range(9): a = math.radians(50 + k * 32.5); sb(m, math.sin(a) * 3.8, math.cos(a) * 3.35, 1.05, .15, 0, 2.3, math.degrees(a))


def tree(m, r, h, bark, leaves, crown=1., seed=0, limbs=6, low=.55, glow=0., roots=7, lean=0):
    g = np.random.default_rng(abs(int(seed)))
    m.lathe(0, 0, 0, [(r * 1.9, -1, shade(bark, -.2)), (r * 1.55, 0, shade(bark, -.1)), (r * 1.12, h * .06, bark), (r * .95, h * .2, bark), (r * .8, h * .45, shade(bark, .08)), (r * .45, h * .7, shade(bark, .1)), (r * .1, h * .88, shade(bark, .1))], 12, lean=(lean, 0))
    for k in range(roots): a = 2 * math.pi * k / roots + g.random() * .5; m.tube([(math.sin(a) * r * .8, r * 1.3, math.cos(a) * r * .8), (math.sin(a) * r * 1.6, r * .4, math.cos(a) * r * 1.6), (math.sin(a + .2) * r * 2.6, -.35, math.cos(a + .2) * r * 2.6)], r * .34, shade(bark, -.05), 7, r * .10)
    for k in range(limbs):
        a = 2 * math.pi * k / limbs + g.random() * .7; y = h * (low + .3 * k / limbs); L = h * .24 * crown * (1.15 - .4 * k / limbs)
        e = (math.sin(a) * L, y + L * .55, math.cos(a) * L); m.tube([(0, y, 0), (e[0] * .5, y + L * .18, e[2] * .5), e], r * .30, bark, 6, r * .08)
        for q in range(3):
            c = leaves[g.integers(len(leaves))]; R = h * .105 * crown * (1.1 + .5 * g.random()); m.crown(e[0] + (g.random() - .5) * R * 1.5, e[1] + R * (.2 + .5 * q * .6), e[2] + (g.random() - .5) * R * 1.5, R, c, g, 46, .74, glow=glow, leaf=min(.62, R * .4))
    for q in range(4): c = leaves[q % len(leaves)]; R = h * .15 * crown; m.crown((g.random() - .5) * R * 1.4, h * .84 + (q - 1) * R * .28, (g.random() - .5) * R * 1.4, R, c, g, 64, .74, glow=glow, leaf=min(.66, R * .36))


def windstair(m, r0, w, h, turns, c, a0=0., rise=.28, rail=True):
    n = int(round(h / rise)); da = turns * 360 / n
    for k in range(n):
        a = a0 + k * da; q = math.radians(a); R = r0 + w / 2; y = h * (k + 1) / n
        m.box(math.sin(q) * R, y - .12, math.cos(q) * R, 2 * (r0 + w) * math.tan(math.radians(da) / 2) * 1.12, .12, w, shade(c, .1 * math.sin(k * 2.1)), yaw=a, bev=.02); sb(m, math.sin(q) * R, math.cos(q) * R, 2 * (r0 + w) * math.tan(math.radians(da) / 2) * .62, w / 2, y - .5, y, a)
    if rail: m.tube([(math.sin(math.radians(a0 + k * da)) * (r0 + w - .08), h * (k + 1) / n + .95, math.cos(math.radians(a0 + k * da)) * (r0 + w - .08)) for k in range(0, n, 2)], .05, shade(c, -.2), 5); [m.box(math.sin(math.radians(a0 + k * da)) * (r0 + w - .08), h * (k + 1) / n, math.cos(math.radians(a0 + k * da)) * (r0 + w - .08), .08, .95, .08, shade(c, -.25), bev=.01) for k in range(0, n, 3)]


@K(["town/hearthglade/treehouse_a", "town/hearthglade/treehouse_b"], 700)
def _(m, i):
    s = V(i); tree(m, .95, 14, "8a5f42", ["7fc04a", "9ad05a", "5fa848"] if s == 0 else ["a8d05a", "e8c84a", "7fb84a"], 1.0, 3 + s, low=.72)
    m.lathe(0, 4.78, 0, [(3.3, 0, "8f6240"), (3.4, .05, "c99658"), (3.4, .22, "d9a868")], 14); sr(m, 0, 0, 3.4, 4.6, 5.0); sr(m, 0, 0, 1.2, 0, 14)
    for k in range(7): a = k * .8976; m.tube([(math.sin(a) * .7, 3.0, math.cos(a) * .7), (math.sin(a) * 2.9, 4.8, math.cos(a) * 2.9)], .12, "80553a", 6)
    m.lathe(0, 5, 0, [(2.05, 0, "e0b478"), (2.15, 1.2, "ecc68c"), (2.0, 2.3, "e0b478")], 12); leafroof(m, 3.0, 2.3, 7.1, "6fb048" if s == 0 else "d9a83a", 11)
    m.door(0, 5, 2.02, .95, 1.8, "4f8a5a", "80553a"); [m.window(math.sin(math.radians(a)) * 2.05, 5.7, math.cos(math.radians(a)) * 2.05, .8, .9, "80553a", yaw=a, round_=True) for a in (80, 160, 250)]
    windstair(m, 3.42, 1.15, 5.0, .93, "c99658", a0=8.)
    for k in range(3, 14):      # the rail of the deck, open where the stair comes up
        a = k * 25.7 - 20; q = math.radians(a)
        if 325 < (a % 360) or (a % 360) < 40: continue
        m.box(math.sin(q) * 3.28, 5, math.cos(q) * 3.28, .1, 1.0, .1, "80553a", bev=.01); m.box(math.sin(q) * 3.28, 5.9, math.cos(q) * 3.28, 1.5, .09, .1, "c99658", yaw=a, bev=.02)
    lantern(m, 1.6, 6.9, 2.4); lantern(m, -1.6, 6.9, 2.4); sr(m, 0, 0, 2.1, 5, 8)


@K("town/hearthglade/bower", 300)
def _(m, i):
    for s in (-1, 1):
        for z in np.linspace(-1.8, 1.8, 6): m.tube([(s * 2.3, -.3, z), (s * 2.35, 1.4, z), (s * 1.5, 2.7, z), (0, 3.3, z)], .1, "8a5f42", 6, .05)
    g = np.random.default_rng(2)
    for k in range(70): a = g.random() * math.pi; z = (g.random() - .5) * 4; m.crown(math.cos(a) * 2.45, .5 + math.sin(a) * 2.85, z, .34 + g.random() * .22, ["6fb04a", "88c458", "5a9c48", "f7a0c4", "fff0f4"][g.integers(5)], g, 7, .8, core=False, leaf=.26)
    m.box(0, .02, 0, 3.0, .05, 3.2, "c99658", bev=.01); lantern(m, 0, 2.9, 1.2); sb(m, 2.3, 0, .25, 2.0, 0, 2.6); sb(m, -2.3, 0, .25, 2.0, 0, 2.6); sb(m, 0, -1.9, 2.3, .15, 0, 2.6)
    m.raw([(math.cos(a) * 2.3, .1 + math.sin(a) * 2.9, -1.9) for a in np.linspace(0, math.pi, 9)], [q for k in range(1, 8) for q in ((0, k, k + 1), (0, k + 1, k))], "5f9a45")


@K("town/hearthglade/fireplace", 260)
def _(m, i):
    for k in range(13): a = k * .4833; m.rock(math.sin(a) * 1.45, 0, math.cos(a) * 1.45, .62, .5, .55, "b0a8b4", seed=k, seg=7)
    for k in range(6): a = k * 1.047; m.tube([(math.sin(a) * .95, .05, math.cos(a) * .95), (math.sin(a) * .12, 1.5, math.cos(a) * .12)], .12, "6b4632", 7, .09)
    m.ball(0, .2, 0, .8, ("ff7a2a", .92), 10, sy=.45); sr(m, 0, 0, 1.6, 0, .55)
    for s in (-1, 1): m.tube([(s * 1.75, -.2, 0), (s * 1.7, 1.9, 0)], .06, HG["dark"], 6)
    m.tube([(-1.8, 1.8, 0), (1.8, 1.8, 0)], .05, HG["dark"], 6); m.lathe(.0, .95, 0, [(.1, 0, "3d4150"), (.36, .15, "4a4f60"), (.38, .4, "4a4f60"), (.32, .5, "5a6072")], 10); m.tube([(0, 1.8, 0), (0, 1.4, 0)], .02, IRON, 4)


@K(["town/hearthglade/rope_bridge", "town/lanternroot/rope_bridge"], 300)
def _(m, i):
    L = 8 if "hearth" in i else 10; deck(m, L, 1.8, -.55, "c99a68", "rope", posts_=False, thick=.09); m.solids = [["b", 0, 0, 0, .95, L / 2, -.19, 0]] + [["b", s * 1.0, 0, 0, .08, L / 2, -.3, .67] for s in (-1, 1)]


@K("town/hearthglade/log_bench")
def _(m, i): m.on(0, .36, 0, 0, 1, 0, 90); m.lathe(0, -1, 0, [(.24, 0, "e8c48c"), (.25, .02, "8f6240"), (.25, 1.98, "8f6240"), (.24, 2.0, "e8c48c")], 9); m.on(); [m.rock(s * .7, 0, 0, .4, .22, .5, "a8a0ac", seed=3 + s) for s in (-1, 1)]; sb(m, 0, 0, 1.0, .25, 0, .55)


@K("town/hearthglade/gate", 400)
def _(m, i):
    for s in (-1, 1): m.tube([(s * 2.9, -.6, 0), (s * 3.0, 1.6, .1), (s * 2.7, 3.6, 0), (s * 1.4, 5.3, 0), (-s * .3, 5.9, .1 * s)], .42, "8a5f42", 9, .16); m.lathe(s * 3.0, 0, 0, [(1.0, -.6, "7a5238"), (.62, .4, "8a5f42"), (.4, 1.2, "8a5f42")], 9); sr(m, s * 2.95, 0, .6, 0, 4); lantern(m, s * 1.7, 4.8, .1, s=1.2)
    g = np.random.default_rng(4)
    for k in range(34): a = math.pi * (k + .5) / 34; m.crown(math.cos(a) * 3.1, 2.6 + math.sin(a) * 3.3, (g.random() - .5) * .8, .42 + g.random() * .3, ["6fb04a", "88c458", "5a9c48", "f7a0c4"][g.integers(4)], g, 18, .8, leaf=.27)
    m.box(0, 4.2, .1, 1.9, .55, .12, "d8b07a", bev=.05); m.tube([(-.7, 4.7, .1), (-.7, 5.6, .1)], .02, ROPE, 4); m.tube([(.7, 4.7, .1), (.7, 5.6, .1)], .02, ROPE, 4)


@K(["town/hearthglade/palisade", "town/emberhall/palisade"], 300)
def _(m, i):
    e = "ember" in i; L, h, c, r = (5, 3.7, "7a4030", .26) if e else (4, 2.2, "b0804e", .17); n = int(L / (r * 1.9))
    for k in range(n): x = -L / 2 + L * (k + .5) / n; q = h * (1 + .07 * math.sin(k * 2.3)); m.lathe(x, 0, 0, [(r, -.8, shade(c, -.2)), (r, q - .4, shade(c, .08 * math.sin(k * 1.7))), (.02, q, shade(c, .2))], 7); (m.ball(x, q - .28, 0, r * 1.05, "f4f8ff", 6, sy=.6) if e else 0)
    m.box(0, h * .35, .0, L, .14, r * 2.4, shade(c, -.2), bev=.03); m.box(0, h * .72, .0, L, .14, r * 2.4, shade(c, -.2), bev=.03); sb(m, 0, 0, L / 2, r * 1.2, 0, h)


@K("town/hearthglade/totem", 260)
def _(m, i): m.lathe(0, 0, 0, [(.45, -.5, "7a5238"), (.4, .3, "a5744a"), (.42, 1.2, "b98552"), (.36, 1.25, "a5744a"), (.4, 2.2, "b98552"), (.2, 2.6, "a5744a"), (.02, 2.7, "a5744a")], 10); [m.ball(s * .17, 1.85, .34, .13, ("ffd98a", .7), 8) for s in (-1, 1)]; [m.ball(s * .17, 1.85, .43, .06, "4a3550", 6) for s in (-1, 1)]; m.box(0, 1.55, .4, .12, .22, .14, GOLD, bev=.04); [m.box(s * .5, 1.0, 0, .22, .95, .4, "c99658", bev=.08) for s in (-1, 1)]; [m.tube([(s * .2, 2.4, 0), (s * .42, 3.0, 0)], .09, "a5744a", 6, .02) for s in (-1, 1)]; sr(m, 0, 0, .55, 0, 2.7)


# ---------------------------------------------------------------- Millbrook
@K(["town/millbrook/cottage_a", "town/millbrook/cottage_b", "town/millbrook/cottage_c"], 900)
def _(m, i):
    k = V(i); w, d, h = [(7, 6, 6.2), (7.6, 5.6, 6.0), (5.6, 6, 7.2)][k]; st = dict(MILL, door=["4f86d6", "d8605a", "3f9a8a"][k]); al = ["z", "x", "z"][k]
    house(m, w, d, h, st, doorx=[0, -1.8, .9][k], floors=2 if k == 2 else 1, along=al, seed=k, flowers=True, roofh=h * .58 if k != 2 else h * .42, swoop=.2, chimney=1)
    rh = h * .58 if k != 2 else h * .42; t = m.T.copy(); m.on(0, 0, 0, 90 if al == "x" else 0); flowers_on_roof(m, w if al == "z" else d, d if al == "z" else w, rh, h - rh - .06, n=110, seed=k); m.T = t
    [m.crown(s * (w / 2 - .4), .4, d / 2 + .45, .46, "6fae44", np.random.default_rng(int(s) + 5), 20, .8, leaf=.2) for s in (-1, 1)]; [m.ball(s * (w / 2 - .4) + q * .2, .75, d / 2 + .6, .12, c, 5) for s in (-1, 1) for q, c in ((-1, "f58ab8"), (0, "fff6e8"), (1, "ffd75a"))]


@K(["town/millbrook/windmill"], 3000)
def _(m, i):
    m.lathe(0, 0, 0, [(3.7, -1.6, "b8aea8"), (3.7, .5, "c9bfae"), (3.35, .6, "fbf4e4"), (2.9, 5, "fff8ea"), (2.55, 9.4, "f8efdc"), (2.9, 9.5, "5b8fd6"), (2.95, 9.8, "5b8fd6")], 16)
    m.spike(0, 9.8, 0, 2.75, 4.0, "86b84a", 16, .1, 7, 1.12, GOLD); g = np.random.default_rng(1)
    for k in range(60): a = g.random() * 6.28; t = g.random() * .8; r = 2.75 * 1.12 * (1 - t) ** 1.16; m.ball(math.sin(a) * r, 9.85 + 4.0 * t, math.cos(a) * r, .17, ["f58ab8", "fff6e8", "ffd75a", "b58af0"][g.integers(4)], 5)
    m.on(0, 10.2, 2.3, 0, 1, 90); m.lathe(0, 0, 0, [(.35, 0, "8a5a3a"), (.3, 1.4, "8a5a3a")], 9); m.on()
    m.door(0, .3, 3.45, 1.3, 2.4, "4f86d6", "c9bfae", steps=1); [m.window(math.sin(math.radians(a)) * r, y, math.cos(math.radians(a)) * r, .9, 1.2, "5b8fd6", MILL["glass"], yaw=a) for a, y, r in ((0, 5, 2.85), (90, 3, 3.05), (270, 3, 3.05), (180, 5, 2.85), (60, 6.8, 2.7), (300, 6.8, 2.7))]
    m.lathe(0, 3.9, 0, [(3.9, 0, "b98552"), (3.95, .15, "d0a068")], 16) if False else None; sr(m, 0, 0, 3.6, -1, 12)


@K("town/millbrook/windmill_sails", 3000)
def _(m, i):
    m.on(0, 0, 0, 0, 1, 90); m.lathe(0, -.1, 0, [(.42, 0, "8a5a3a"), (.4, .4, GOLD), (.05, .75, GOLD)], 10); m.on()
    for k in range(4):
        m.on(0, 0, .15, 0, 1, 0, k * 90); m.box(0, .2, 0, .2, 6.6, .16, "8a5a3a", taper=.04, bev=.02)
        for y in np.linspace(1.3, 6.6, 8): m.box(.62, y, 0, 1.25, .06, .06, "b98552", bev=.01)
        m.box(1.22, 1.3, 0, .07, 5.4, .06, "b98552", bev=.01); q = m.part; m.cloth(lambda u, v: (.12 + v * 1.1, 1.35 + u * 5.2, .05 + .22 * math.sin(math.pi * v) * .8), 6, 3, "ffffff", "fff1d2", part=None); m.part = q
    m.on()


@K("town/millbrook/barn", 900)
def _(m, i):
    st = dict(MILL, wall="b8584a", wall2="c46a56", trim="f6ecd8", door="f6ecd8", stone="c9bfae"); house(m, 9, 7, 7, st, floors=1, along="z", roofh=3.9, chimney=0, back=False, doorx=None); m.doors.append([0, 3.6, 0])
    for s in (-1, 1): m.box(s * .95, .3, 3.5, 1.8, 2.7, .12, "8f4036", bev=.02); m.box(s * .95, .35, 3.58, 1.7, .14, .06, "f6ecd8", bev=.01); m.box(s * .95, 2.8, 3.58, 1.7, .14, .06, "f6ecd8", bev=.01)
    flowers_on_roof(m, 9, 7, 3.9, 3.04, n=100, seed=8)


@K("town/millbrook/inn", 1200)
def _(m, i):
    house(m, 12, 8, 9, dict(MILL, roof="8abb4e"), floors=2, along="x", roofh=4, balcony=True, chimney=1, flowers=True, seed=5, swoop=.2, jetty=.25); t = m.T.copy(); m.on(0, 0, 0, 90); flowers_on_roof(m, 8.5, 12.5, 4, 4.94, n=190, seed=9); m.T = t
    m.on(3.6, 5.0, 3.4); m.gable(2.6, 2.6, 1.6, "8abb4e", y=1.5, over=.3, rows=4, gable="fbf4e4"); m.box(0, 0, 0, 2.4, 1.6, 2.4, "fbf4e4"); m.window(0, .3, 1.2, 1.1, 1.3, "5b8fd6", MILL["glass"]); m.on(-3.6, 5.0, 3.4); m.gable(2.6, 2.6, 1.6, "8abb4e", y=1.5, over=.3, rows=4, gable="fbf4e4"); m.box(0, 0, 0, 2.4, 1.6, 2.4, "fbf4e4"); m.window(0, .3, 1.2, 1.1, 1.3, "5b8fd6", MILL["glass"]); m.on()
    m.box(1.9, 2.4, 4.4, .1, .1, 1.1, IRON, bev=.01); m.lathe(1.9, 1.5, 4.7, [(.42, 0, "3f6fae"), (.42, .06, "3f6fae")], 12) if 0 else m.ball(1.9, 1.95, 4.75, .36, ("ffe08a", .6), 9, sx=.3); lantern(m, -1.2, 2.9, 4.45)


@K("town/millbrook/bridge", 600)
def _(m, i):
    stone_span(m, 12, 3.5, .9, "e6ddd2", "f6efe4", 6); [flowerbox(m, s * 1.75, 1.35 + (.55 if abs(z) < 2 else .15), z, 1.0) for s in (-1, 1) for z in (-3.4, -1.2, 1.2, 3.4)]


@K(["town/millbrook/fence", "town/evernight/fence", "props/stone_wall"], 160)
def _(m, i):
    if "evern" in i:
        for k in range(9): x = -1.9 + k * .475; m.lathe(x, 0, 0, [(.045, -.2, "33304e"), (.045, 1.7, "4a4670"), (.10, 1.75, "6a64a0"), (.005, 2.1, "8a84c8")], 4, smooth=False)
        for y in (.3, 1.4): m.box(0, y, 0, 4, .08, .08, "4a4670", bev=.01)
        sb(m, 0, 0, 2, .12, 0, 2); return
    for x in (-1.45, 1.45): m.lathe(x, 0, 0, [(.1, -.4, "e6dcc8"), (.09, 1.0, "fff8ea"), (.02, 1.15, "fff8ea")], 6)
    for y, q in ((.4, .04), (.8, -.03)): m.tube([(-1.5, y, 0), (0, y + q, .02), (1.5, y, 0)], .055, "f6ecd8", 5)
    for k in range(7): m.box(-1.2 + k * .4, .15, .06, .13, .85 + .08 * math.sin(k * 2.1), .04, "fff8ea", bev=.02)
    sb(m, 0, 0, 1.5, .1, 0, 1.05)


@K("town/millbrook/fence_gate", 160)
def _(m, i): [m.lathe(x, 0, 0, [(.13, -.4, "e6dcc8"), (.12, 1.3, "fff8ea"), (.18, 1.35, "fff8ea"), (.02, 1.55, "fff8ea")], 7) for x in (-1.45, 1.45)]; [sr(m, x, 0, .14, 0, 1.3) for x in (-1.45, 1.45)]; m.box(-1.3, .2, .75, .08, .8, 1.4, "f6ecd8", bev=.02)


@K(["town/millbrook/well", "town/lanternroot/well", "town/saffra/well"], 260)
def _(m, i):
    c, r, p = {"m": ("d0c6bc", "86b84a", "b98552"), "l": ("7a6a98", "f58ac8", "5a4070"), "s": ("f0dcae", "2a6fd0", "e8b64a")}[i.split("/")[1][0]]
    for k in range(3): [m.box(math.sin(a) * .85, k * .32 - (.4 if k == 0 else 0), math.cos(a) * .85, .52, .33 + (.4 if k == 0 else 0), .34, shade(c, .08 * math.sin(j * 2.1 + k)), yaw=math.degrees(a), bev=.05) for j, a in enumerate(np.linspace(0, 6.283, 11)[:-1] + .3 * k)]
    m.lathe(0, .5, 0, [(.72, 0, "2f6f9a"), (.72, .02, ("4fb8d8", .3))], 12); posts(m, (-.85, .85), (0,), 2.2, p, .08); m.gable(1.6, 1.9, .9, r, y=2.1, over=.2, rows=4, yaw=90); m.tube([(-.85, 1.75, 0), (.85, 1.75, 0)], .07, p, 7); m.tube([(0, 1.75, 0), (0, 1.25, 0)], .015, ROPE, 4); m.lathe(0, .95, 0, [(.13, 0, WOOD), (.17, .28, WOOD)], 8); sr(m, 0, 0, 1.05, 0, 1.0); sr(m, .85, 0, .1, 0, 2.4); sr(m, -.85, 0, .1, 0, 2.4)


STALL = {"town/millbrook/stall_a": ("ff7a6a", "fff6e6", "b98552", 0), "town/millbrook/stall_b": ("5b8fd6", "fff6e6", "b98552", 1), "town/aurenhal/stall_a": ("ff7a6a", "fff6e6", "c99a78", 0), "town/aurenhal/stall_b": ("1fb6b4", "ffffff", "c99a78", 1), "town/aurenhal/stall_c": ("9a6ae0", "ffd76a", "c99a78", 2), "town/saffra/stall_a": ("ff8a4a", "fff0c8", "a8743c", 1), "town/saffra/stall_b": ("2ec4c4", "ffd98a", "a8743c", 2)}


@K(list(STALL), 200)
def _(m, i):
    c, c2, w, kind = STALL[i]; posts(m, (-1.45, 1.45), (-.9,), 2.75, w, .07); posts(m, (-1.45, 1.45), (1.0,), 2.2, w, .07)
    m.cloth(lambda u, v: ((u - .5) * 3.3, 2.85 - v * .75 - .12 * math.sin(math.pi * v), -1.0 + v * 2.4), 8, 4, c, c2, 8, part=None); m.cloth(lambda u, v: ((u - .5) * 3.3, 2.1 - v * .28 * (1 if int(u * 16) % 2 else .75), 1.4), 16, 1, c, c2, 8)
    m.box(0, .0, .45, 2.8, .85, .9, w, bev=.03); m.cloth(lambda u, v: ((u - .5) * 2.86, .86 - v * .7, .92 + .02 * math.sin(u * 20)), 8, 1, c, c2, 4, part=None); m.box(0, .85, .45, 2.9, .06, 1.0, shade(w, .2), bev=.01)
    g = np.random.default_rng(kind)
    if kind == 0:
        for b in range(4):
            m.box(-1.05 + b * .7, .9, .5, .6, .14, .7, "a8794a", bev=.02)
            for k in range(9): m.ball(-1.05 + b * .7 + (k % 3 - 1) * .17, 1.08 + .03 * (k % 2), .3 + (k // 3) * .2, .09, ["e8483a", "f2a33a", "9fcb45", "b56ae0"][b], 6)
    elif kind == 1:
        for k in range(6): m.lathe(-1.15 + k * .46, .91, .3 + .3 * (k % 2), [(.08, 0, "a85a3a"), (.16, .14, ["d8704a", "3f9ac0", "e8b64a"][k % 3]), (.07, .32, "c8684a"), (.11, .38, "e08a60")], 8)
        for k in range(3): m.box(-1 + k * 1.0, .91, .75, .7, .13, .22, ["9a6ae0", "ff8a6a", "3fb8a0"][k], bev=.05)
    else:
        for k in range(8): m.lathe(-1.2 + k * .34, .91, .3 + .32 * (k % 2), [(.08, 0, ("5fe8d8", .7) if k % 3 == 0 else ("ff7ac8", .7) if k % 3 == 1 else ("ffd24a", .7)), (.11, .1, ("8ff8e8", .7) if k % 3 == 0 else ("ffa0dc", .7) if k % 3 == 1 else ("ffe48a", .7)), (.035, .22, "e8e0f0"), (.045, .32, "b98552")], 8)
        m.box(.8, .91, .75, .4, .08, .3, "c4453a", bev=.02)
    lantern(m, 1.1, 2.3, 1.1, s=.8); sb(m, 0, .45, 1.45, .55, 0, .95); [sr(m, x, -.9, .1, 0, 2.7) for x in (-1.45, 1.45)]


@K("town/millbrook/signpost", 200)
def _(m, i): KIT["props/signpost"][0](m, i)


@K("town/millbrook/flowerbox")
def _(m, i): flowerbox(m, 0, 0, .2, 1.4)


@K("town/millbrook/watermill_wheel", 500)
def _(m, i):
    m.on(0, 0, 0, 0, 1, 0, 90); m.lathe(0, -.5, 0, [(1.75, 0, DARK), (2.0, 0, WOOD), (2.0, .1, WOOD), (1.75, .1, DARK), (1.75, 0, DARK)], 18, cap=False); m.lathe(0, .4, 0, [(1.75, 0, DARK), (2.0, 0, WOOD), (2.0, .1, WOOD), (1.75, .1, DARK), (1.75, 0, DARK)], 18, cap=False); m.lathe(0, -.8, 0, [(.18, 0, DARK), (.18, 1.6, DARK)], 9)
    for k in range(12): a = k * 30; m.box(math.sin(math.radians(a)) * 1.8, -.5, math.cos(math.radians(a)) * 1.8, .08, 1.0, .5, "a5744a", yaw=a, bev=.01)
    for k in range(4): [m.box(0, y, 0, 3.6, .1, .14, WOOD, yaw=k * 45, bev=.01) for y in (-.5, .4)]
    m.on()


@K("town/millbrook/arbor", 260)
def _(m, i):
    posts(m, (-1.35, 1.35), (-.5, .5), 2.4, "fff8ea", .07); g = np.random.default_rng(6)
    for z in (-.5, .5): m.tube([(math.cos(a) * 1.4, 2.3 + math.sin(a) * .9, z) for a in np.linspace(0, math.pi, 9)], .06, "fff8ea", 6)
    for k in range(60): a = g.random() * math.pi * 1.25 - .125 * math.pi; r = 1.42; m.crown(math.cos(a) * r, 2.3 + math.sin(a) * (.95 if math.sin(a) > 0 else 2.4), (g.random() - .5) * 1.3, .24 + g.random() * .16, ["6fae44", "7fc04a", "f58ab8", "ff9ac4", "fff0f4"][g.integers(5)], g, 6, .9, core=False, leaf=.17)
    [sr(m, s * 1.4, 0, .3, 0, 2.6) for s in (-1, 1)]


# ---------------------------------------------------------------- Aurenhal
@K(["town/aurenhal/house_%s" % q for q in "abcdef"] + ["town/aurenhal/house_narrow"], 2600)
def _(m, i):
    k = 6 if "narrow" in i else V(i); st = dict(CITY, roof=ROOFS[k % 6], door=["3f6fae", "a8506a", "4f8a7a", "7a5aa6", "3f8a9a", "c07a4a", "5a6fb8"][k])
    if k == 0: house(m, 8, 8, 10.5, st, floors=2, along="z", seed=1, flowers=True)
    if k == 1:
        house(m, 9.4, 8, 12, st, doorx=2.4, floors=2, along="x", balcony=True, seed=2, jetty=.2, roofh=5)
        m.on(-2.3, 0, 2.6); m.box(0, .3, 0, 3.6, 8.6, 3.4, st["wall"], taper=.05); m.gable(3.6, 3.6, 3.2, st["roof"], y=8.8, over=.45, gable=st["wall2"], ridge=GOLD, rows=6); [m.window(0, y, 1.68, 1.4, 1.8, GOLD, st["glass"], sill=st["stone"]) for y in (1.6, 5.4)]; m.on(); m.lathe(-2.3, 12.1, 4.7, [(.1, 0, GOLD), (.01, .8, GOLD)], 6)
    if k == 2: house(m, 8, 7.6, 11.5, st, doorx=-2, floors=3, along="z", seed=3, jetty=.3, roofh=4.2)
    if k == 3:
        house(m, 11, 6.4, 11, st, floors=2, along="x", seed=4, roofh=4.6, doorx=0); m.on(0, 0, .0)
        t = m.T.copy(); m.on(0, 0, 0); m.box(0, 3.6, 3.7, 10.8, .3, 1.7, st["stone"], bev=.05); [m.lathe(x, 0, 4.2, [(.3, -1, st["stone"]), (.3, .3, st["stone"]), (.2, .45, st["wall"]), (.18, 3.0, st["wall"]), (.32, 3.3, GOLD), (.32, 3.6, st["stone"])], 9) for x in (-5, -1.8, 1.8, 5)]; [sr(m, x, 4.2, .3, 0, 3.6) for x in (-5, -1.8, 1.8, 5)]; [flowerbox(m, x, 3.95, 4.3, 2.0) for x in (-3.4, 0, 3.4)]; m.T = t
    if k == 4:
        house(m, 8.4, 8, 11, st, doorx=1.8, floors=2, along="z", seed=5); m.on(-3.4, 0, 3.3); m.lathe(0, 0, 0, [(1.75, -1.6, st["stone"]), (1.75, .4, st["stone"]), (1.6, .5, st["wall"]), (1.55, 9.4, st["wall2"]), (1.8, 9.6, GOLD), (1.85, 9.9, GOLD)], 14); m.spike(0, 9.9, 0, 1.75, 4.6, st["roof"], 14, .5, 8); [m.window(math.sin(math.radians(a)) * 1.55, y, math.cos(math.radians(a)) * 1.55, .8, 1.5, GOLD, st["glass"], yaw=a) for a, y in ((-10, 2), (-60, 4.5), (20, 5), (-30, 7.4), (60, 7.4), (-90, 7.4))]; m.on(); sr(m, -3.4, 3.3, 1.7, -1, 12)
    if k == 5:
        house(m, 8.6, 8.6, 12, st, doorx=-2.2, floors=2, along="hip", seed=6, roofh=4.8); m.on(3.5, 0, 3.5); m.lathe(0, 0, 0, [(2.0, -1.6, st["stone"]), (2.0, .4, st["stone"]), (1.85, .5, st["wall"]), (1.85, 7.0, st["wall2"]), (2.1, 7.2, GOLD), (2.15, 7.4, GOLD)], 16); m.spike(0, 7.4, 0, 2.0, 3.4, shade(st["roof"], .1), 16, .3, 7); m.door(0, .3, 1.8, 1.3, 2.4, st["door"], st["stone"], yaw=45) if 0 else None; [m.window(math.sin(math.radians(a)) * 1.82, y, math.cos(math.radians(a)) * 1.82, 1.1, 1.8, GOLD, st["glass"], yaw=a) for a in (10, 45, 80) for y in (1.2, 4.5)]; m.on(); sr(m, 3.5, 3.5, 1.95, -1, 10)
    if k == 6: house(m, 5.5, 7.4, 12, st, doorx=-1.0, floors=3, along="z", seed=7, jetty=.35, roofh=4.4, balcony=False)


@K("town/aurenhal/arch_house", 2600)
def _(m, i):
    st = dict(CITY, roof=ROOFS[1]); m.arch(10, 5.6, 7.6, 4.4, 4.9, st["wall"], point=.2, foot=1.6, trim=st["stone"]); m.box(0, 5.5, 0, 10.5, .3, 8.1, st["stone"], bev=.05); m.box(0, 5.7, 0, 10.2, 3.2, 7.8, st["wall2"], taper=.04); m.gable(7.8, 10.2, 4.2, st["roof"], y=8.8, over=.6, gable=st["wall2"], ridge=GOLD, yaw=90)
    for s in (0, 180):
        t = m.T.copy(); m.on(0, 0, 0, s); [m.window(x, 6.4, 3.88, 1.1, 1.7, GOLD, st["glass"], sill=st["stone"]) for x in (-3.4, -1.1, 1.1, 3.4)]; [flowerbox(m, x, 6.3, 4.1) for x in (-1.1, 1.1)]; [m.window(x, 1.4, 3.78, 1.0, 1.7, GOLD, st["glass"]) for x in (-3.7, 3.7)]; m.T = t
    lantern(m, 0, 4.9, 3.6, ("8ff4ea", .95), 1.4, GOLD); sb(m, -3.7, 0, 1.4, 3.9, -1.6, 12); sb(m, 3.7, 0, 1.4, 3.9, -1.6, 12); sb(m, 0, 0, 5.1, 3.9, 5.3, 12)


@K(["town/aurenhal/wall"], 4000)
def _(m, i):
    w = "f4eae4"; m.on(); m.prism([(1.9, -2.4), (1.6, 1.2), (1.45, 7.2), (1.8, 7.6), (1.8, 8.4), (-1.5, 8.4), (-1.5, -2.4)], -6.02, 6.02, w) if 0 else None
    t = m.T.copy(); m.on(0, 0, 0, -90); m.prism([(2.1, -3), (1.75, 1.2), (1.45, 6.6), (1.75, 7.1), (1.75, 7.5), (-1.45, 7.5), (-1.45, -3)], -6.02, 6.02, w); m.T = t      # +x of the profile is outward (+z)
    m.box(0, 6.3, 1.5, 12.05, .5, .3, "3fbcb8", bev=.03); m.box(0, 7.5, 1.45, 12.05, .55, .5, "e6dade", bev=.04); m.box(0, 7.5, -1.35, 12.05, .75, .25, "e6dade", bev=.04)
    for k in range(5): m.box(-4.8 + k * 2.4, 8.0, 1.45, 1.35, 1.1, .5, w, bev=.08); m.box(-4.8 + k * 2.4, 9.0, 1.45, 1.0, .22, .56, GOLD, bev=.05)
    for x in (-6, 0): m.box(x if x else 0, -3, 1.6, .9, 10, .9, "ece0dc", taper=.18, bev=.08)
    for k in range(16): g = k * 1.7; m.box(-5.5 + (g * 3.1) % 11, .8 + (g * 1.9) % 5, 1.62 - .03 * ((g * 1.9) % 5), .9, .32, .12, ["e8dcdc", "fff6f0", "dfd2da"][k % 3], bev=.03)
    sb(m, 0, 0, 6.05, 1.6, -3, 7.5); sb(m, 0, 1.5, 6.05, .3, 7.4, 9.2)


@K("town/aurenhal/wall_tower", 4000)
def _(m, i):
    tower(m, 4.6, 12.0, "f6ece6", "3fbcb8", 20, foot=3, slits=8); m.lathe(0, 11.6, 0, [(4.9, 0, "e6dade"), (5.3, .5, "f6ece6"), (5.3, 1.6, "f6ece6"), (5.0, 1.6, "e6dade"), (5.0, .6, "e6dade")], 20); [m.box(math.sin(a) * 5.1, 13.1, math.cos(a) * 5.1, 1.0, .9, .5, "f6ece6", yaw=math.degrees(a)) for a in np.linspace(0, 6.283, 13)[:-1]]
    m.lathe(0, 12, 0, [(3.4, 0, "f6ece6"), (3.3, 1.6, "f6ece6")], 18); m.spike(0, 13.4, 0, 3.7, 7.0, ROOFS[0], 20, .5, 10); sr(m, 0, 0, 4.9, -3, 18)


@K("town/aurenhal/gate", 4000)
def _(m, i):
    m.arch(9, 13, 6.0, 7.4, 9.0, "f8efe8", foot=3, point=.35, trim=GOLD, seg=14); m.box(0, 13, 0, 9.4, .5, 6.6, "3fbcb8", bev=.06); [m.box(-3.6 + 1.8 * k, 13.5, s * 3.0, 1.1, 1.1, .5, "f8efe8", bev=.06) for k in range(5) for s in (-1, 1)]
    for s in (-1, 1):
        m.on(s * 6.4, 0, 0); tower(m, 3.3, 15, "f8efe8", "3fbcb8", 18, foot=3, slits=7); m.lathe(0, 15, 0, [(3.7, 0, "e6dade"), (3.8, .9, "f8efe8"), (3.2, .95, "f8efe8"), (3.0, 2.2, "f8efe8")], 18); m.spike(0, 17, 0, 3.4, 6.6, ROOFS[0], 18, .55, 10); m.on(); sr(m, s * 6.4, 0, 3.4, -3, 22); sb(m, s * 4.0, 0, .32, 3.0, -3, 9.5)
        m.on(s * 6.4, 13.2, 3.4); m.cloth(lambda u, v: ((u - .5) * 1.8, -v * 6.5 + .8 * abs(u - .5) * v ** 6, .12 + .1 * math.sin(v * 4)), 4, 8, "1fb6b4"); m.raw([(0, -1.4, .3), (-.55, -2.6, .3), (0, -4.0, .3), (.55, -2.6, .3)], [(0, 1, 2), (0, 2, 3)], "fff6e0"); m.box(0, 0, .05, 2.1, .14, .16, GOLD, bev=.02); m.on()
    m.crystal(0, 10.6, 3.2, .55, 2.4, "2fc9c9", "c8fff6", .9); sb(m, 0, 0, 4.5, 3, 9.3, 14); m.box(0, 8.6, 0, 7.6, .7, .3, IRON, bev=.02); [m.box(-3 + k, 7.6, 0, .12, 1.4, .12, IRON, bev=.02) for k in range(7)]


@K("town/aurenhal/bridge", 4000)
def _(m, i):
    stone_span(m, 40, 9, 0, "d9cdc6", "e8ddd5", 9, arches=3, rh=1.1)
    for z in (-20, -6.67, 6.67, 20):
        for s in (-1, 1): m.box(s * 4.35, -9, z, 1.3, 10.8, 1.5 if abs(z) < 19 else .8, "f8f0ea", bev=.08); m.box(s * 4.35, 1.8, z, 1.5, .25, 1.7 if abs(z) < 19 else 1.0, GOLD, bev=.05); (m.lathe(s * 4.35, 2.05, z, [(.1, 0, GOLD), (.08, 1.5, GOLD), (.3, 1.7, GOLD), (.42, 2.0, ("7ff0e6", .95)), (.3, 2.6, ("c8fff6", .95)), (.05, 2.9, GOLD)], 8) if abs(z) < 19 else 0)


@K("town/aurenhal/market_hall", 3000)
def _(m, i):
    for x in np.linspace(-8, 8, 5):
        for z in (-5, 5): m.lathe(x, 0, z, [(.6, -1.2, "d9cfd6"), (.6, .4, "e6dade"), (.38, .6, "f8efe6"), (.34, 4.0, "f8efe6"), (.6, 4.5, GOLD), (.62, 4.9, "e6dade")], 12); sr(m, x, z, .5, 0, 4.9)
    m.box(0, 4.9, 0, 17.4, .6, 11.4, "f8efe6", bev=.08); m.gable(11.4, 17.4, 5.2, ROOFS[0], y=5.4, over=.8, swoop=.55, rows=10, gable="f1dfd6", ridge=GOLD, yaw=90); m.box(0, 9.0, 0, 3, 1.4, 3, "f8efe6"); m.spike(0, 10.3, 0, 2.0, 2.6, ROOFS[2], 10, .4, 6)
    m.box(0, -.8, 0, 17.6, .95, 11.6, "e0d4d6", bev=.05); sb(m, 0, 0, 8.8, 5.8, -.8, .15); [lantern(m, x, 4.8, 0, ("ffd98a", .95), 1.6, GOLD) for x in (-5.5, 0, 5.5)]; sb(m, 0, 0, 8.8, 5.8, 4.9, 9)


@K("town/aurenhal/smithy", 2600)
def _(m, i):
    st = dict(CITY, roof="3f8fa8", wall="e8dcd8", wall2="dccccc", door="8a4a3a"); m.on(2.6, 0, 0); house(m, 5.8, 8.6, 10, st, floors=2, along="z", seed=9, chimney=0, roofh=4.2, solid=False); m.on()
    m.box(-2.9, -1.6, 0, 5.4, 1.75, 8.6, "a89cab", bev=.05); posts(m, (-5.3, -.6), (3.9,), 4.0, "8a6a5a", .25); m.box(-2.9, 0, -4.0, 5.6, 4.2, .6, "d8ccd0"); m.box(-5.4, 0, -1.6, .5, 4.2, 5.0, "d8ccd0"); m.gable(8.6, 5.6, 2.6, "3f8fa8", y=4.0, over=.5, rows=6, gable=None, yaw=90, x=-2.9, ridge=GOLD)
    m.box(-3.6, 0, -2.7, 2.6, 1.2, 1.9, "8f84a0"); m.box(-3.6, 1.2, -2.6, 1.9, .12, 1.2, ("ff7a26", .95)); m.lathe(-3.6, 2.2, -2.9, [(1.5, 0, "9a8fa8"), (.8, 1.4, "9a8fa8"), (.7, 7.4, "b0a4b8"), (.95, 7.6, GOLD), (.95, 8.1, "9a8fa8")], 4, smooth=False); m.box(-.9, .15, 1.0, .5, 1.0, 1.0, WOOD)
    sb(m, 2.6, 0, 2.9, 4.4, -1, 8); sb(m, -2.9, -4.0, 2.8, .35, 0, 5); sb(m, -5.4, -1.6, .3, 2.5, 0, 4.2); sb(m, -3.6, -2.7, 1.3, 1.0, 0, 4); sb(m, -2.9, 0, 2.7, 4.3, -1.6, .15); sr(m, -5.3, 3.9, .3, 0, 4); m.box(.0, 5.6, 4.45, .1, .1, .1, IRON)


@K("town/aurenhal/mages_tower", 6000)
def _(m, i):
    P = [(8.0, -3, "d9cfe0"), (7.4, .5, "e8dcee"), (5.6, 3.5, "f8efee"), (4.7, 10, "f8efee"), (4.2, 20, "f6eaf0"), (4.6, 23, "f8efee"), (5.6, 24.2, "b58af0"), (5.7, 25, GOLD), (4.4, 25.2, "f8efee"), (4.1, 29, "f8efee"), (4.7, 30, GOLD)]
    m.lathe(0, 0, 0, P, 22, twist=60); m.spike(0, 30, 0, 4.3, 11, "2a9fc8", 22, .7, 13, 1.15); [m.spike(math.sin(a) * 5.2, y, math.cos(a) * 5.2, 1.35, 4.6, "7a5ad0", 12, .5, 7) or m.lathe(math.sin(a) * 5.2, y - 5, math.cos(a) * 5.2, [(.2, 0, GOLD), (1.2, 1.8, "f8efee"), (1.2, 5, "f8efee")], 12) for a, y in ((.8, 17), (2.9, 21), (5.0, 14))]
    for k in range(16): a = k * 41; y = 5 + k * 1.45; r = 5.2 - .055 * k * 1.4; m.window(math.sin(math.radians(a)) * r, y, math.cos(math.radians(a)) * r, .9, 2.0, GOLD, ("b8a0ff", .7) if k % 2 else ("8ff0ea", .7), yaw=a)
    m.window(0, 11, 4.55, 2.6, 5.0, GOLD, ("9fd8ff", .75)); m.door(0, .9, 6.9, 2.4, 4.2, "5a4ab0", GOLD, steps=4, stone="e0d4e4"); m.box(0, 0, 5.6, 4.4, 5.4, 2.8, "f0e6f0", taper=.1); m.gable(4.4, 3.2, 2.6, "7a5ad0", y=5.3, over=.4, rows=5, gable="f0e6f0", ridge=GOLD, z=5.6)
    for y, r, t in ((27, 7.2, 14), (33.5, 6.2, -12)):
        m.on(0, y, 0, 0, 1, t, t * .6); m.lathe(0, 0, 0, [(r, 0, (GOLD, .35)), (r + .35, .12, ("ffe08a", .5)), (r, .24, (GOLD, .35)), (r - .1, .12, (GOLD, .35)), (r, 0, (GOLD, .35))], 40, cap=False); [m.ball(math.sin(a) * r, .1, math.cos(a) * r, .42, (["8ff0ea", "ff9ae0", "ffe08a"][k % 3], .9), 9) for k, a in enumerate(np.linspace(0, 6.283, 6)[:-1])]; m.on()
    sr(m, 0, 0, 6.6, -3, 30); sb(m, 0, 5.6, 2.3, 1.45, -1, 7)


@K("town/aurenhal/warriors_hall", 3500)
def _(m, i):
    st = dict(CITY, roof="2a8fb0", door="8a3a4a"); m.box(0, -2, 0, 22.4, 2.9, 14.4, "d0c4cc", bev=.1); m.box(0, .9, 0, 21, 7.2, 13, st["wall"], taper=.15, bev=.2); [m.lathe(x, .9, 6.9, [(.75, 0, "e0d4da"), (.6, .4, st["wall"]), (.52, 5.6, st["wall"]), (.85, 6.2, GOLD), (.85, 6.6, "e0d4da")], 12) for x in (-9.6, -6.4, 6.4, 9.6, -3.2, 3.2)]
    m.box(0, 7.5, .6, 22, 1.0, 14.6, "e0d4da", bev=.1); [m.lathe(x, 0, 0, [], 3) if 0 else m.ball(x, 8.0, 7.95, .6, ["c4453a", "3f78c8", GOLD][k % 3], 10, sz=.25) for k, x in enumerate(np.linspace(-9.4, 9.4, 11))]
    m.gable(14.4, 22, 6.2, st["roof"], y=8.4, over=.6, swoop=-.35, rows=11, gable="f1dfd6", ridge=GOLD, yaw=90); m.door(0, .9, 6.52, 3.6, 5.4, "8a3a4a", GOLD, steps=3, stone="d9cfd6"); [m.window(x, 2.4, 6.45, 1.3, 3.2, GOLD, st["glass"]) for x in (-8, -4.8, 4.8, 8)]
    for s in (-1, 1): m.box(s * 4.2, 0, 9.0, 1.5, 1.3, 2.6, "e0d4da"); m.ball(s * 4.2, 2.0, 8.7, .75, GOLD, 9, sz=1.4); m.ball(s * 4.2, 2.9, 9.7, .62, GOLD, 9); m.ball(s * 4.2, 2.85, 9.5, .85, shade(GOLD, -.2), 9, sz=.6); sb(m, s * 4.2, 9.0, .8, 1.35, 0, 3.4)
    sb(m, 0, 0, 11.2, 7.2, -2, 12); [ss(m, 0, 7.9, 2.6, 1.0, 0, .9)]


@K("town/aurenhal/inn", 3000)
def _(m, i):
    st = dict(CITY, roof="28a8a0", door="b0603a", wall="fbf0e0"); house(m, 15, 9.6, 12.5, st, floors=2, along="x", balcony=True, flowers=True, seed=11, roofh=5, jetty=.3)
    for s in (-1, 1): m.on(s * 4.6, 0, 3.6); m.box(0, 3.4, 0, 4.0, 5.4, 4.0, "f6e4d4", taper=.04); m.box(0, -1, 0, 3.8, 4.5, 3.8, st["wall"]); m.gable(4.0, 4.4, 3.4, st["roof"], y=8.7, over=.45, gable="f1dfd6", ridge=GOLD, rows=6); [m.window(0, y, 1.98, 1.7, 2.0, GOLD, st["glass"], sill=st["stone"]) for y in (1.2, 4.9)]; flowerbox(m, 0, 4.8, 2.3, 2.0); m.on(); sb(m, s * 4.6, 3.6, 2.1, 2.1, -1, 9)
    m.crystal(0, 9.0, 5.5, .5, 2.2, "ffd24a", "fff6c8", .9, sides=5); m.box(0, 11.2, 5.0, .12, .12, 1.4, IRON); [lantern(m, s * 1.8, 3.4, 5.4, ("ffd98a", .95), 1.3, GOLD) for s in (-1, 1)]


@K("town/aurenhal/stables", 2600)
def _(m, i):
    m.box(0, -1.5, 0, 18, 1.6, 8.6, "cfc3c0"); m.box(0, .1, -3.6, 18, 3.6, .7, "f3e8de"); [m.box(x, .1, -.6, .3, 2.6 if abs(x) < 8.5 else 3.6, 6.4, "c99a78" if abs(x) < 8.5 else "f3e8de") for x in np.linspace(-8.8, 8.8, 7)]; posts(m, np.linspace(-8.8, 8.8, 7), (3.4,), 3.7, "a8786a", .2)
    for k in range(6): x = -7.33 + k * 2.93; m.box(x, .1, 2.7, 2.6, 1.3, .14, "a8686a", bev=.03); m.box(x, .1, -1.6, 2.5, .3, 2.6, "e8c860", bev=.1); (m.ball(x, 2.0, 2.4, .32, ["a8683a", "f0e0c8", "6a4a3a"][k % 3], 8, sz=1.6) if k % 2 else 0)
    m.gable(8.6, 18, 4.0, ROOFS[4], y=3.6, over=.7, swoop=.45, rows=8, gable="f1dfd6", ridge=GOLD, yaw=90); m.box(0, 5.6, 0, 2.4, 2.2, 2.4, "f8efe6"); m.spike(0, 7.7, 0, 1.6, 2.4, ROOFS[1], 8, .3, 6); sb(m, 0, -.4, 9.0, 3.4, -1.5, 5)


@K("town/aurenhal/temple", 4500)
def _(m, i):
    m.lathe(0, 0, 0, [(9, -2, "d9cfd6"), (9, .3, "e6dade"), (8.4, .32, "e6dade"), (8.4, .6, "f0e6e6"), (7.8, .62, "f0e6e6"), (7.8, .9, "f8efe6")], 28); m.lathe(0, .9, 0, [(5.2, 0, "f8efe6"), (5.1, 8, "f8efe6"), (5.6, 8.4, GOLD), (5.7, 9, "e6dade")], 24)
    for k in range(12): a = (k + .5) * 30; x, z = math.sin(math.radians(a)) * 6.9, math.cos(math.radians(a)) * 6.9; m.lathe(x, .9, z, [(.6, 0, "e6dade"), (.42, .4, "fbf4ee"), (.36, 6.8, "fbf4ee"), (.65, 7.4, GOLD), (.65, 7.8, "e6dade")], 10); sr(m, x, z, .45, .9, 9)
    m.lathe(0, 8.7, 0, [(7.6, 0, "e6dade"), (7.7, .9, "f8efe6"), (6.2, 1.0, "f8efe6"), (6.1, 1.9, GOLD)], 28); m.lathe(0, 10.4, 0, [(6.0, 0, "1fa8b0"), (5.9, 1.4, "28b8b8"), (5.1, 3.4, "35c6c2"), (3.4, 5.2, "4fd4ca"), (1.2, 6.3, "6fe0d4"), (1.0, 6.5, GOLD), (.9, 7.6, GOLD), (1.2, 7.7, GOLD)], 28); m.crystal(0, 18.0, 0, .55, 2.6, "2fc9c9", "d8fff8", .9)
    m.door(0, .9, 5.08, 2.4, 4.6, "3f8a9a", GOLD, steps=3, stone="e6dade"); [m.window(math.sin(math.radians(a)) * 5.12, 3, math.cos(math.radians(a)) * 5.12, 1.2, 3.6, GOLD, ("a8f4f0", .7), yaw=a) for a in (45, 90, 135, 180, 225, 270, 315)]; m.solids += [["r", 0, 0, 9, -2, .3], ["r", 0, 0, 8.4, -2, .6], ["r", 0, 0, 7.8, -2, .9], ["r", 0, 0, 5.2, 0, 16]]


@K("town/aurenhal/crown_hall", 6000)
def _(m, i):
    w = "f8efe8"; m.box(0, -2, 0, 30, 3.0, 22, "d9cfd6", bev=.15); m.box(0, 1, -.5, 26, 11, 18, w, taper=.3, bev=.3); m.box(0, 11.6, -.5, 27, .9, 19, GOLD, bev=.1); m.gable(18, 26, 8, ROOFS[0], y=12.3, over=.7, swoop=.45, rows=13, gable="f1dfd6", ridge=GOLD, yaw=90, z=-.5)
    m.box(0, 1, 7.8, 12, 17, 5, w, taper=.3, bev=.25); m.gable(12, 6, 7.5, ROOFS[0], y=17.8, over=.6, swoop=.5, rows=10, gable="f1dfd6", ridge=GOLD, z=7.8); m.on(0, 13.4, 10.15, 0, 1, 90); m.lathe(0, 0, 0, [(3.0, 0, GOLD), (2.9, .3, GOLD), (2.5, .32, GOLD)], 24, cap=False); m.lathe(0, .1, 0, [(2.5, 0, ("8ff4ee", .8)), (2.5, .02, ("c8a0ff", .8))], 24); m.on(); [m.box(0, 13.4 - 2.4 * 0, 10.45, .14, .1, .1, GOLD) for _ in (0,)]
    for a in range(0, 180, 30): m.on(0, 13.4, 10.4, 0, 1, 0, a); m.box(0, -2.5, 0, .16, 5.0, .12, GOLD, bev=.02); m.on()
    m.door(0, 1, 10.3, 4.2, 7.6, "3f6fae", GOLD, steps=5, stone="e6dade"); [m.window(s * x, 3.0, 8.55, 1.6, 6.4, GOLD, ("a8f0f0", .65)) for s in (-1, 1) for x in (8.2, 11.0)]; [m.window(s * 13.0, 3.0, z, 1.6, 6.4, GOLD, ("a8f0f0", .65), yaw=90 * s) for s in (-1, 1) for z in (-6, -2, 2, 6)]
    for x, z, h, r in ((-7.2, 8.6, 23, 1.9), (7.2, 8.6, 23, 1.9), (-13, -8, 20, 2.1), (13, -8, 20, 2.1), (0, -2, 31, 3.0)):
        m.on(x, 0, z); m.lathe(0, 0, 0, [(r * 1.2, -2, "e6dade"), (r, 3, w), (r * .92, h * .9, w), (r * 1.15, h * .96, GOLD), (r * 1.15, h, "e6dade")], 14); m.spike(0, h, 0, r * 1.05, h * .42, ROOFS[1], 14, .6, 9); [m.window(math.sin(q) * r * .93, h * .78, math.cos(q) * r * .93, .8, 2.2, GOLD, ("ffe2a0", .7), yaw=math.degrees(q)) for q in (0, 1.57, 3.14, 4.71)]; m.on()
    sb(m, 0, 0, 15, 11, -2, 1); sb(m, 0, -.5, 13.4, 9.4, 1, 20); sb(m, 0, 8, 7.5, 2.8, 1, 20); ss(m, 0, 11.9, 3.4, 1.4, -.1, 1.0)


@K("town/aurenhal/pavilion", 700)
def _(m, i): m.lathe(0, 0, 0, [(3.1, -1, "d9cfd6"), (3.1, .3, "f0e6e6")], 16); [m.lathe(math.sin(a) * 2.5, .3, math.cos(a) * 2.5, [(.2, 0, "e6dade"), (.13, .2, "fbf4ee"), (.12, 2.6, "fbf4ee"), (.25, 2.9, GOLD)], 8) for a in np.linspace(0, 6.283, 9)[:-1]]; m.lathe(0, 3.2, 0, [(2.9, 0, GOLD), (2.9, .25, "f8efe6")], 16); m.spike(0, 3.45, 0, 2.6, 2.6, ROOFS[2], 16, .3, 7); m.solids += [["r", 0, 0, 3.1, -1, .3]] + [["r", math.sin(a) * 2.5, math.cos(a) * 2.5, .18, .3, 3.2] for a in np.linspace(0, 6.283, 9)[:-1]]


@K("town/aurenhal/fountain", 500)
def _(m, i):
    W = ("6fe0ea", .35); m.lathe(0, 0, 0, [(4.5, -1, "d9cfd6"), (4.5, .55, "f0e6e6"), (4.4, .75, "fbf4ee"), (3.9, .75, "fbf4ee"), (3.9, .5, "d9cfd6")], 26, cap=False); m.lathe(0, .5, 0, [(3.95, 0, W)], 26) if 0 else m.lathe(0, .45, 0, [(3.95, 0, W), (3.95, .08, W)], 26)
    m.lathe(0, 0, 0, [(.9, 0, "f0e6e6"), (.5, .9, "fbf4ee"), (.45, 1.8, "fbf4ee"), (2.1, 2.5, "fbf4ee"), (2.2, 2.7, GOLD), (2.05, 2.66, W)], 20); m.lathe(0, 2.6, 0, [(.45, 0, "fbf4ee"), (.3, .9, "fbf4ee"), (1.1, 1.5, "fbf4ee"), (1.15, 1.65, GOLD), (1.05, 1.6, W)], 16); m.crystal(0, 4.2, 0, .35, 1.7, "2fc9c9", "d8fff8", .9)
    for k in range(8): a = k * .7854; m.tube([(math.sin(a) * 2.15, 2.65, math.cos(a) * 2.15), (math.sin(a) * 2.7, 2.4, math.cos(a) * 2.7), (math.sin(a) * 3.05, .5, math.cos(a) * 3.05)], .06, ("c8f8fc", .5), 5, .1)
    sr(m, 0, 0, 4.5, -1, .75); sr(m, 0, 0, 1.6, 0, 5)


def figure(m, h, c, robe=True, arm="up", x=0, z=0):
    k = h / 6.; m.lathe(x, 0, z, [(1.0 * k, 0, shade(c, -.1)), (.85 * k, 1.0 * k, c), (.6 * k, 2.6 * k, c), (.75 * k, 3.6 * k, c), (.62 * k, 4.4 * k, c), (.22 * k, 4.75 * k, c)], 12, ry=.8); m.ball(x, 5.15 * k, z, .42 * k, shade(c, .1), 10, 1.15)
    m.tube([(x - .62 * k, 4.2 * k, z), (x - 1.0 * k, 3.2 * k, z + .3 * k), (x - .5 * k, 2.8 * k, z + .8 * k)], .2 * k, c, 7, .13 * k); m.tube([(x + .62 * k, 4.2 * k, z), (x + 1.2 * k, 4.6 * k, z + .2 * k), (x + 1.3 * k, 6.0 * k, z + .3 * k)] if arm == "up" else [(x + .62 * k, 4.2 * k, z), (x + 1.0 * k, 3.2 * k, z + .3 * k), (x + .3 * k, 2.9 * k, z + .9 * k)], .2 * k, c, 7, .13 * k)


@K(["town/aurenhal/statue_a", "town/aurenhal/statue_b"], 900)
def _(m, i):
    m.box(0, -1, 0, 2.8, 2.0, 2.8, "d9cfd6", bev=.1); m.box(0, 1.0, 0, 2.3, .8, 2.3, "f0e6e6", bev=.1); m.box(0, 1.2, 1.17, 1.2, .35, .06, GOLD, bev=.02); m.on(0, 1.8, 0); a = V(i) == 0; figure(m, 4.6, "f4ece8", arm="up" if a else "in")
    if a: m.crystal(1.0, 4.7, .25, .25, 1.1, "2fc9c9", "d8fff8", .9); m.lathe(0, 4.25, 0, [(.32, 0, GOLD), (.38, .25, GOLD), (.33, .05, GOLD)], 8, cap=False)
    else: m.box(.0, .0, .85, .26, 3.0, .08, "e8dce0", bev=.03); m.box(0, 2.3, .85, .95, .14, .16, GOLD, bev=.03); [m.raw([(s * .3, 3.4, -.4), (s * 1.9, 5.0, -.8), (s * 1.6, 2.6, -.7), (s * .5, 1.7, -.5)], [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)], "f8f0ee") for s in (-1, 1)]
    m.on(); sb(m, 0, 0, 1.4, 1.4, -1, 6)


@K("town/aurenhal/plaza", 900)
def _(m, i):
    """A star of eight points, half light and half dark, in rings of stone; small lights along its rim."""
    R = [(26, "bdb0b2"), (24.5, "3f9d9c"), (24.0, "cabdb9"), (19.2, "a99cae"), (18.7, "c6b8b4"), (8.4, "4f9f9f"), (8.0, "bfb1b4"), (3.4, GOLD), (3.1, "8f7fb8")]
    for (r, c), (r1, _) in zip(R, R[1:] + [(0.01, "")]): m.lathe(0, 0, 0, [(r1, .06, c), (r, .06, c)][::-1], 64, cap=False, smooth=False)
    m.lathe(0, 0, 0, [(26.1, -.6, "a89ca4"), (26, .06, "bdb0b2")], 64, cap=False); at = lambda r, a, y=.075: (r * math.sin(math.radians(a)), y, r * math.cos(math.radians(a)))
    for k in range(16):      # long points between short ones
        a = k * 22.5; tip, w, y = ((18.4, 45, .09) if k % 4 == 0 else (15.4, 45, .084) if k % 2 == 0 else (12.4, 45, .076)); b = 6.4 if k % 2 == 0 else 7.6
        for s, c in ((-1, "e2cfa4" if k % 2 == 0 else "9fd0cc"), (1, "b98f5a" if k % 2 == 0 else "4f9c9c")):
            P = [at(3.4, a, y), at(b, a + s * w * .5, y), at(tip, a, y)]; m.raw(P, [(0, 1, 2), (0, 2, 1)], c)
    for k in range(24):
        a = k * 15 + 7.5; P = [at(20.7, a, .08), at(21.6, a + .8, .08), at(22.5, a, .08), at(21.6, a - .8, .08)]; m.raw(P, [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)], ("4fbfb8", .45) if k % 2 else ("9a7cd0", .4))
    for k in range(48): a = k * 7.5; m.box(math.sin(math.radians(a)) * 25.2, .06, math.cos(math.radians(a)) * 25.2, .12, .012, 1.3, "8f8290", yaw=a, bev=.003)
    for r in (10.6, 13.2, 15.8, 20.1, 23.1): m.lathe(0, 0, 0, [(r - .05, .066, "9b8f98"), (r, .066, "9b8f98")][::-1], 64, cap=False, smooth=False)
    for k in range(40): a = k * 9; m.box(math.sin(math.radians(a)) * 13.6, .058, math.cos(math.radians(a)) * 13.6, .07, .012, 10.0, "9b8f98", yaw=a, bev=.002)
    m.solids.append(["r", 0, 0, 26, -.6, .06])


@K("town/aurenhal/zite_anchor", 1500)
def _(m, i):
    for k, r in enumerate((6.0, 5.2, 4.4)): m.lathe(0, 0, 0, [(r, -.5 if k == 0 else .25 * k, "e6dade"), (r, .25 * (k + 1), "fbf4ee")], 28); m.solids.append(["r", 0, 0, r, -.5, .25 * (k + 1)])
    m.lathe(0, .75, 0, [(2.6, 0, GOLD), (2.6, .15, GOLD), (2.3, .16, ("a8fff4", .97))], 24); m.ball(0, .95, 0, 1.1, ("d8fffa", .98), 12, .35)
    for k in range(6): a = k * 1.0472; s, c = math.sin(a), math.cos(a); m.tube([(s * 3.6, .6, c * 3.6), (s * 4.1, 2.2, c * 4.1), (s * 3.7, 3.9, c * 3.7), (s * 2.5, 5.0, c * 2.5)], .3, GOLD, 8, .06); m.ball(s * 3.95, 1.4, c * 3.95, .3, ("5fe8e0", .9), 8); sr(m, s * 3.8, c * 3.8, .4, 0, 4)


@K("town/aurenhal/terrace_wall", 2600)
def _(m, i):
    w = "e4d8d1"; t = m.T.copy(); m.on(0, 0, 0, -90); m.prism([(1.0, -1), (.72, 3.7), (-.9, 3.7), (-.9, -1)], -5.02, 5.02, w); m.T = t; m.box(0, 3.66, -.05, 10.05, .34, 2.1, "e8ddd4", bev=.06); m.box(0, -1, .95, 10.05, 1.45, .3, "c9bdc2", bev=.06); [m.box(x, -1, .82, .8, 4.75, .5, "e8ddd4", taper=.05, bev=.06) for x in (-5, -1.66, 1.66)]
    g = np.random.default_rng(3); GREEN = ["5f9a4e", "78b85c", "4f8a50", "8cc86a"]
    for x, long in ((-3.7, 2.9), (-2.4, 1.6), (.4, 3.2), (3.0, 2.2), (4.1, 1.2)):      # ivy that hangs from the edge, with flowers in it
        for k in range(int(long / .42)): q = k * .42; m.leaves(x + .35 * math.sin(q * 2 + x), 3.75 - q, .82 + .07 * q, .42 - .07 * q, 6, GREEN, g, .24); (k % 3 == 1 and m.leaves(x + .3 * math.sin(q * 2 + x), 3.7 - q, .95 + .07 * q, .3, 2, ["f7a0c8", "fff0f6", "ffc8e0"], g, .15))
    [m.box(-4 + k * 1.3, .6 + 1.0 * (k % 3), .86 - .05 * (k % 3), .7, .28, .1, "e4d8da", bev=.02) for k in range(7)]
    sb(m, 0, 0, 5.03, 1.02, -1, 4)


def stairs(m, w, rise, run, c, trim, n=None, side=True, low=1.):
    n = n or max(3, int(round(rise / .33)))
    for k in range(n): z = run / 2 - run * (k + .5) / n; m.box(0, -low, z, w, low + rise * (k + 1) / n, run / n * 1.04, shade(c, .05 * (k % 2)), bev=.03)
    ss(m, 0, 0, w / 2, run / 2, 0, rise)
    if side:
        for s in (-1, 1): m.prism([(0, 0)] * 0 + [(-run / 2 - .3, -low), (-run / 2 - .3, .9), (run / 2, rise + .9), (run / 2, -low)], 0, 0, c) if 0 else None; t = m.T.copy(); m.T = t @ M().on(s * (w / 2 + .1), 0, 0, 90).T; m.prism([(-run / 2 - .3, -low), (-run / 2 - .3, .75), (run / 2, rise + .75), (run / 2, -low)], -.28, .28, trim); m.T = t; sb(m, s * (w / 2 + .1), 0, .3, run / 2 + .2, -low, rise * .5 + .5); sb(m, s * (w / 2 + .1), -run / 4, .3, run / 4 + .1, -low, rise + .7); m.lathe(s * (w / 2 + .1), .75, run / 2 + .05, [(.3, 0, trim), (.18, .2, trim), (.42, .7, trim), (.46, .8, GOLD), (.3, .78, "6fae58")], 9); [m.ball(s * (w / 2 + .1) + q * .18, 1.7, run / 2 + .05 + .1 * q, .2, cc, 6) for q, cc in ((-1, "f7a0c8"), (0, "8cc86a"), (1, "fff0f6"))]


@K("town/aurenhal/stairs", 1500)
def _(m, i): stairs(m, 7.4, 4, 9, "cfc2bd", "e6dad2")


@K("town/aurenhal/balustrade", 500)
def _(m, i): m.box(0, 0, 0, 5.02, .2, .5, "d2c6c4", bev=.04); m.box(0, .9, 0, 5.02, .2, .5, "e6dbd2", bev=.05); [m.lathe(-2.2 + k * .55, .2, 0, [(.09, 0, "dfd3cb"), (.16, .25, "dfd3cb"), (.07, .7, "dfd3cb")], 7) for k in range(9)]; [m.box(x, -.2, 0, .5, 1.45, .6, "dfd3cb", bev=.06) for x in (-2.5,)]; m.ball(-2.5, 1.45, 0, .25, GOLD, 8); sb(m, 0, 0, 2.52, .25, 0, 1.1)


@K("town/aurenhal/arch", 1500)
def _(m, i): m.arch(6.0, 6.2, 1.8, 3.8, 5.0, "f8efe8", foot=1, point=.3, trim=GOLD, seg=12); m.box(0, 6.2, 0, 6.5, .35, 2.3, "e6dade", bev=.06); m.gable(2.0, 6.2, 1.1, ROOFS[3], y=6.5, over=.25, rows=4, ridge=GOLD, yaw=90); lantern(m, 0, 4.95, 0, ("8ff4ea", .95), 1.2, GOLD); [sb(m, s * 2.45, 0, .55, .95, -1, 6.4) for s in (-1, 1)]


@K("town/aurenhal/lamp", 320)
def _(m, i): m.lathe(0, 0, 0, [(.3, -.5, "d9cfd6"), (.3, .2, "f0e6e6"), (.1, .4, GOLD), (.06, 2.9, GOLD)], 9); m.tube([(0, 2.8, 0), (0, 3.4, .05), (0, 3.75, .3), (0, 3.6, .55)], .05, GOLD, 6); m.lathe(0, 3.0, .55, [(.08, 0, ("d8fffa", .97)), (.17, .15, ("8ff4ea", .97)), (.14, .42, ("5fe0dc", .97)), (.24, .4, GOLD), (.05, .66, GOLD)], 8); m.lathe(0, 2.75, 0, [(.05, 0, GOLD), (.16, .12, GOLD), (.05, .25, GOLD)], 8); sr(m, 0, 0, .22, 0, 3.5)


@K(["town/aurenhal/bench", "town/lanternroot/bench"])
def _(m, i):
    if "lantern" in i: m.tube([(-.9, .42, 0), (0, .38, .06), (.9, .42, 0)], .2, "6a4a86", 8); [m.lathe(s * .6, 0, 0, [(.12, -.2, "d8c8e8"), (.1, .3, "d8c8e8"), (.3, .34, "f58ac8"), (.05, .46, "f8a8d8")], 8) for s in (-1, 1)]
    else: m.box(0, .4, 0, 2.0, .14, .6, "f8f0ea", bev=.05); [m.box(s * .7, -.2, 0, .24, .62, .5, "e6dade", bev=.05) for s in (-1, 1)]; [m.ball(s * .98, .5, 0, .13, GOLD, 7) for s in (-1, 1)]
    sb(m, 0, 0, 1.0, .3, 0, .55)


@K("town/aurenhal/flower_urn")
def _(m, i): m.lathe(0, 0, 0, [(.36, -.1, "e6dade"), (.2, .15, "f8f0ea"), (.42, .6, "f8f0ea"), (.48, .72, GOLD), (.36, .7, "5a8a4a")], 11); g = np.random.default_rng(4); m.crown(0, .86, 0, .44, "6fae58", g, 26, .8, leaf=.17); [m.crown((g.random() - .5) * .7, 1.0 + g.random() * .3, (g.random() - .5) * .7, .13, ["f7a0c8", "fff0f6", "ffd0e4", "c8a0f8"][k % 4], g, 5, .9, core=False, leaf=.1) for k in range(12)]; sr(m, 0, 0, .42, 0, .9)


@K(["town/aurenhal/sign_%s" % q for q in "abcd"], 90)
def _(m, i):
    c, k = [("5a4a50", 0), ("3f6fae", 1), ("7a5ad0", 2), ("8a5a3a", 3)][V(i)]; m.box(0, .9, .55, .07, .07, 1.1, IRON, bev=.01); m.tube([(0, .55, .03), (0, .85, .6)], .025, IRON, 4); m.on(-.04, .4, .72, 0, 1, 0, -90); m.lathe(0, 0, 0, [(.42, 0, GOLD), (.42, .08, GOLD)], 14); m.lathe(0, -.01, 0, [(.36, 0, c), (.36, .1, c)], 14); m.on()
    for s in (-1, 1):
        x = s * .07
        if k == 0: m.box(x, .3, .72, .03, .3, .07, "e8dcd0", bev=.005); m.box(x, .52, .72, .03, .13, .32, "c8d2e0", bev=.01)
        if k == 1: m.ball(x, .42, .72, .16, ("ffe08a", .6), 9, sx=.2)
        if k == 2: m.crystal(x, .22, .72, .1, .42, "8ff4ea", "ffffff", .8, sides=4)
        if k == 3: m.tube([(x, .28, .6), (x, .5, .58), (x, .6, .72), (x, .5, .86), (x, .28, .84)], .035, "e8dcd0", 5)


def slender(m, r, h, rh, wall="f8efe8", roof=ROOFS[0]):
    m.lathe(0, 0, 0, [(r * 1.25, -2, "d9cfd6"), (r * 1.2, .5, "e6dade"), (r, 1.4, wall), (r * .88, h * .6, wall), (r * .86, h * .86, wall), (r * 1.2, h * .93, GOLD), (r * 1.22, h, "e6dade")], 14); m.spike(0, h, 0, r * 1.12, rh, roof, 14, .6, 9)
    for k in range(7): a = k * 77; m.window(math.sin(math.radians(a)) * r * .9, h * (.12 + .11 * k), math.cos(math.radians(a)) * r * .9, .7, 1.6, GOLD, ("ffe2a0", .6), yaw=a, bars=False)


@K("town/aurenhal/spire", 5000)
def _(m, i): slender(m, 2.5, 19, 10.5); m.door(0, .3, 2.85, 1.2, 2.3, "3f6fae", "d9cfd6"); m.lathe(0, 13, 0, [(2.2, 0, GOLD), (2.9, .5, "e6dade"), (2.9, .9, "f8efe8"), (2.7, .9, "f8efe8"), (2.2, .5, "f8efe8")], 14, cap=False); sr(m, 0, 0, 2.8, -2, 26)


@K("town/aurenhal/bell_tower", 5000)
def _(m, i):
    m.box(0, -2, 0, 6.4, 20, 6.4, "f8efe8", taper=.35, bev=.35); m.box(0, 17.8, 0, 6.8, .8, 6.8, GOLD, bev=.1); [m.box(sx * 2.5, 18.6, sz * 2.5, 1.1, 5, 1.1, "f8efe8", bev=.12) for sx in (-1, 1) for sz in (-1, 1)]; m.box(0, 23.4, 0, 6.8, .9, 6.8, "e6dade", bev=.1); m.spike(0, 24.2, 0, 3.6, 7.5, ROOFS[5], 12, .55, 10); m.lathe(0, 20.4, 0, [(1.35, 0, GOLD), (1.1, .5, "ffd76a"), (.75, 1.5, GOLD), (.3, 1.9, GOLD), (.1, 2.9, IRON)], 14)
    m.door(0, 0, 3.15, 1.6, 2.8, "4f8a7a", "d9cfd6", steps=1); [m.window(math.sin(math.radians(a)) * 2.95, y, math.cos(math.radians(a)) * 2.95, 1.0, 2.4, GOLD, ("ffe2a0", .6), yaw=a) for a in (0, 90, 180, 270) for y in (6, 11.5)]; sb(m, 0, 0, 3.3, 3.3, -2, 24)


@K("town/aurenhal/canal_bridge", 500)
def _(m, i): stone_span(m, 8, 3.4, 1.3, "f0e6e4", "fbf4ee", 2.4, rh=.8)


@K("town/aurenhal/pergola", 500)
def _(m, i): posts(m, (-1.9, 1.9), (-1.5, 1.5), 2.8, "fbf4ee", .12); [m.box(0, 2.8, z, 4.05, .2, .2, "fbf4ee", bev=.03) for z in (-1.5, 1.5)]; [m.box(-1.8 + k * .72, 2.98, 0, .12, .14, 3.7, "f0e6e6", bev=.02) for k in range(6)]; g = np.random.default_rng(5); [m.crown((g.random() - .5) * 4, 3.2 - (g.random() ** 3) * 1.1, (g.random() - .5) * 3.6, .3 + g.random() * .2, ["b58af0", "c8a4f8", "a478e0", "7ab85a", "e0c8ff"][g.integers(5)], g, 8, 1.1, core=False, leaf=.2) for k in range(64)]; [sr(m, x, z, .15, 0, 2.8) for x in (-1.9, 1.9) for z in (-1.5, 1.5)]


@K("town/aurenhal/glasshouse", 900)
def _(m, i):
    m.box(0, -1.5, 0, 11, 2.2, 7, "e6dade", bev=.08); G = ("c8fff0", .35)
    A = np.linspace(0, math.pi, 13); [m.raw([(x0, .7 + math.sin(a) * 6.6 ** 1.0 * .98, math.cos(a) * 3.3) for a in A] + [(x1, .7 + math.sin(a) * 6.5, math.cos(a) * 3.3) for a in A], [q for k in range(12) for q in ((k, 13 + k, k + 1), (k + 1, 13 + k, 14 + k))], (c, .35)) for x0, x1, c in ((-5.3, -1.8, "a8e8dc"), (-1.8, 1.8, "bff4e4"), (1.8, 5.3, "a8e8dc"))]
    [m.tube([(x, .7 + math.sin(a) * 6.55, math.cos(a) * 3.33) for a in A], .1, GOLD, 5) for x in np.linspace(-5.3, 5.3, 7)]; [m.box(0, .7 + math.sin(a) * 6.55 - .05, math.cos(a) * 3.33, 10.7, .1, .1, GOLD, bev=.01) for a in A[1:-1:2]]
    [m.raw([(x, .7, 0)] + [(x, .7 + math.sin(a) * 6.5, math.cos(a) * 3.3) for a in A], [q for k in range(1, 13) for q in ((0, k, k + 1), (0, k + 1, k))], G) for x in (-5.3, 5.3)]; m.door(0, 0, 3.4, 1.6, 2.8, "3f9a8a", GOLD, glow=("d8fff0", .5)); g = np.random.default_rng(5); [m.ball((g.random() - .5) * 9.5, .9 + g.random() * 2, (g.random() - .5) * 5, .3 + g.random() * .3, (["ff8ad0", "8ff4ea", "ffe08a", "7ac85a"][k % 4], .5), 7) for k in range(40)]; sb(m, 0, 0, 5.5, 3.5, -1.5, 6.5)


@K("town/aurenhal/book_ring", 400)
def _(m, i):
    for k in range(8):
        a = k * 45; q = math.radians(a); m.on(math.sin(q) * 2, .5 * math.sin(k * 2.2), math.cos(q) * 2, a, 1, 35 + 10 * math.sin(k * 1.7), 8 * math.sin(k)); [m.box(s * .19, 0, 0, .36, .05, .5, ("fff4d0", .6), bev=.01) for s in (-1, 1)]; m.box(0, -.05, 0, .82, .05, .56, ["8a3a5a", "3f5aae", "3f8a7a", "b07a3a"][k % 4], bev=.01); m.on()


@K("town/aurenhal/orrery", 400)
def _(m, i):
    m.ball(0, 0, 0, .5, ("ffe08a", .95), 12)
    for r, p, q, c in ((1.1, 15, 0, "8ff4ea"), (1.7, -20, 30, "ff9ae0"), (2.35, 8, -25, "b8a0ff")): m.on(0, 0, 0, 0, 1, p, q); m.lathe(0, -.03, 0, [(r, 0, GOLD), (r + .06, .03, GOLD), (r, .06, GOLD), (r - .06, .03, GOLD), (r, 0, GOLD)], 36, cap=False); m.ball(r, 0, 0, .24, (c, .85), 9); m.ball(-r * .7, 0, r * .714, .14, (GOLD, .4), 8); m.on()


@K("town/aurenhal/swan_boat", 400)
def _(m, i): boat(m, 5.6, 2.0, .9, "fbf4ee", GOLD); m.tube([(0, .7, 2.3), (0, 1.6, 2.9), (0, 2.5, 2.6), (0, 2.9, 2.2), (0, 2.85, 2.6), (0, 2.6, 2.95)], .22, "ffffff", 8, .1); m.box(0, .5, -.3, 1.4, .12, .5, WOOD); lantern(m, 0, 2.4, 3.0, ("8ff4ea", .95), 1., GOLD); sb(m, 0, 0, .9, 2.4, -.3, .5)


def boat(m, L, w, h, c, trim, y=0.):
    n = 12; S = np.linspace(-1, 1, n + 1); V_ = []; C = []
    for s in S:
        b = (1 - abs(s) ** 2.4) * w / 2 + .02; lift = h * .45 * abs(s) ** 3
        for k, (x, yy) in enumerate(((-1, h), (-.92, h * .5), (-.55, .08), (0, -.05), (.55, .08), (.92, h * .5), (1, h))): V_.append((x * b, y + yy + lift - h * .25, s * L / 2)); C.append(lin(shade(c, -.2 + .05 * abs(k - 3) + .1)))
    I = [q for i in range(n) for k in range(6) for q in ((i * 7 + k, i * 7 + k + 1, (i + 1) * 7 + k), (i * 7 + k + 1, (i + 1) * 7 + k + 1, (i + 1) * 7 + k))]
    m.raw(V_, I, np.array(C), True); m.raw(V_, np.array(I)[:, ::-1], np.array(C) * [.75, .75, .8, 1], True)
    for q in (0, 6): m.tube([V_[i * 7 + q] for i in range(n + 1)], .05 * max(1, h), trim, 5)
    for z in np.linspace(-L * .25, L * .25, 3): m.box(0, y + h * .35, z, w * .85 * (1 - abs(2 * z / L) ** 2.4), .08, .28, WOOD, bev=.01)


@K(["props/rowboat", "town/stiltmere/boat", "town/gullsrest/boat_a", "town/gullsrest/boat_b"], 260)
def _(m, i): c, t, L = {"props/rowboat": ("b98552", "e8c080", 4.2), "town/stiltmere/boat": ("6f7a5e", "a8b888", 4.0), "town/gullsrest/boat_a": ("4f86c8", "fff6e6", 5.0), "town/gullsrest/boat_b": ("c84a3a", "fff6e6", 5.0)}[i]; boat(m, L, L * .36, .75, c, t); m.tube([(.9, .55, -.9), (-.3, .6, 1.2)], .035, "e0c090", 5); sb(m, 0, 0, L * .17, L * .42, -.3, .45)


# ---------------------------------------------------------------- Lanternroot
LRB = "6a4a86"


def capp(m, x, y, z, r, h, c, spots, glow=("ffd98a", .85), seg=16, seed=0):
    m.lathe(x, y, z, [(r * .25, -.04 * h, glow), (r * .8, -.10 * h, glow), (r * .98, -.02 * h, shade(c, -.2)), (r, .08 * h, c), (r * .9, .42 * h, shade(c, .1)), (r * .6, .78 * h, shade(c, .18)), (r * .2, .98 * h, shade(c, .22)), (.01, h, shade(c, .22))], seg); g = np.random.default_rng(abs(int(seed)))
    for k in range(spots): a = g.random() * 6.28; t = .2 + g.random() * .65; R = r * (1 - t ** 2.4) ** .5; m.ball(x + math.sin(a) * R, y + h * t, z + math.cos(a) * R, r * (.06 + .06 * g.random()), "fff2f6", 7, .55)


@K(["town/lanternroot/roothouse_a", "town/lanternroot/roothouse_b", "town/lanternroot/roothouse_c"], 1500)
def _(m, i):
    k = V(i); r = [2.9, 2.6, 3.1][k]; tree(m, r, [20, 24, 17][k], LRB, [["3fa8a0", "4fc0b0", "358a98"], ["4fb0a0", "7a8ae0", "3f9aa8"], ["5fc0a8", "3fa8a0", "8a7ae0"]][k], .85, 11 + k, limbs=6, low=.66, roots=8)
    m.door(0, .1, r * 1.42, 1.5, 2.6, ["c8604a", "3f8a9a", "d89a3a"][k], "8a68a8", steps=1, stone="8a7aa0", point=0); [m.window(math.sin(math.radians(a)) * r * (1.06 - y * .013), y, math.cos(math.radians(a)) * r * (1.06 - y * .013), 1.2, 1.2, "8a68a8", ("ffc868", .85), yaw=a, round_=True) for a, y in ((35, 3.4), (-40, 4.6), (10, 7.0), (100, 4), (-110, 5.5), (180, 4.5))]
    [capp(m, math.sin(math.radians(a)) * r * 1.1, y, math.cos(math.radians(a)) * r * 1.1, .7, .45, c, 4, seed=a) for a, y, c in ((60, 2.2, "f58ac8"), (75, 3.0, "3fd0c8"), (-70, 2.6, "f0a050"), (150, 3.5, "f58ac8"))]; m.gable(2.4, 1.6, 1.0, "5a9a68", y=2.9, over=.2, rows=4, z=r * 1.35); sr(m, 0, 0, r * 1.45, -1, 16); lantern(m, 1.3, 2.9, r * 1.5, ("ffc05a", .95))


@K(["town/lanternroot/mushroom_house_a", "town/lanternroot/mushroom_house_b"], 1200)
def _(m, i):
    k = V(i); c = ["e06aa8", "38b8b8"][k]; r = 2.2; m.lathe(0, 0, 0, [(r * 1.2, -1, "d8cbe0"), (r * 1.12, .3, "efe4ee"), (r * .95, 2, "fbf2f4"), (r * .82, 4.0, "f4e8f0")], 16); capp(m, 0, 3.9, 0, 3.6, 3.0, c, 16, ("ffd08a", .8), 20, k); m.door(0, .1, r * 1.05, 1.2, 2.2, "7a5ab0", "a88ac8", steps=1, stone="b8a8c8", point=0)
    [m.window(math.sin(math.radians(a)) * r * .97, 1.8, math.cos(math.radians(a)) * r * .97, 1.0, 1.0, "a88ac8", ("ffd08a", .85), yaw=a, round_=True) for a in (65, 130, 180, 230, 295)]; capp(m, 2.6, 1.1, .8, .8, .6, shade(c, .2), 5); m.lathe(2.6, 0, .8, [(.25, -.3, "efe4ee"), (.18, 1.1, "fbf2f4")], 8); m.lathe(1.2, 6.2, -.8, [(.25, -1.2, "8a7aa0"), (.25, .8, "8a7aa0"), (.35, .85, "8a7aa0")], 8); sr(m, 0, 0, r * 1.15, -1, 6.5)


@K("town/lanternroot/platform", 700)
def _(m, i):
    m.lathe(0, -.25, 0, [(3.4, 0, "7a5a90"), (3.5, .05, "b08ab8"), (3.5, .25, "c49ac4")], 14); [m.tube([(math.sin(a) * 1.6, -2.4, math.cos(a) * 1.6), (math.sin(a) * 3.1, -.2, math.cos(a) * 3.1)], .13, LRB, 6) for a in np.linspace(0, 6.283, 8)[:-1]]; sr(m, 0, 0, 3.5, -.5, 0)
    [(m.lathe(math.sin(a) * 3.35, 0, math.cos(a) * 3.35, [(.08, 0, LRB), (.07, 1.0, LRB), (.13, 1.05, ("ffc868", .8))], 7)) for a in np.linspace(.45, 5.85, 10)]; m.tube([(math.sin(a) * 3.35, .95, math.cos(a) * 3.35) for a in np.linspace(.45, 5.85, 20)], .045, "c49ac4", 5)


@K("town/lanternroot/stair_walk", 300)
def _(m, i):
    """From the last tread of Percy, AD's winding stair (it ends in front) round the trunk to its landing (it lies at the back)."""
    A = [math.radians(-8 + 14.5 * k) for k in range(12)]
    for k, a in enumerate(A): m.box(math.sin(a) * 1.0, -.09, math.cos(a) * 1.0, .43, .09, 1.42, ["9a6a48", "a87650", "8e6042"][k % 3], bev=.02, yaw=math.degrees(a)); sb(m, math.sin(a) * .98, math.cos(a) * .98, .22, .74, .7, 0, math.degrees(a))
    m.tube([(math.sin(a) * 1.66, .92, math.cos(a) * 1.66) for a in A], .04, "b98552", 6); [m.lathe(math.sin(a) * 1.66, -.1, math.cos(a) * 1.66, [(.05, 0, "7a5238"), (.045, 1.05, "a5744a")], 6) for a in A[::3]]


@K("town/lanternroot/spiral_stair", 600)
def _(m, i): windstair(m, 1.7, 1.4, 5, .9, "b08ab8", a0=10)


@K(["town/lanternroot/mushroom_lamp_a", "town/lanternroot/mushroom_lamp_b", "town/lanternroot/mushroom_lamp_c"], 320)
def _(m, i): k = V(i); h = [1.1, 2.0, 3.0][k]; c = [("5ff0e0", .9), ("ff9ad8", .9), ("ffc868", .9)][k]; m.lathe(0, 0, 0, [(h * .10, -.3, "c8b8d8"), (h * .06, h * .5, "e8dcf0"), (h * .05, h * .8, "f4e8f8")], 8); capp(m, 0, h * .8, 0, h * .3, h * .24, shade(c[0], -.1), 5, c, 12, k); m.lathe(0, h * .72, 0, [(h * .05, 0, c), (h * .2, h * .06, c), (h * .22, h * .07, c)], 12); sr(m, 0, 0, h * .08, 0, h)


@K("town/lanternroot/gate", 500)
def _(m, i): [m.tube([(s * 3.4, -.8, 0), (s * 3.6, 2, .2), (s * 3.0, 4.6, 0), (s * 1.2, 6.2, 0), (-s * .8, 6.4, .2 * s)], .6, LRB, 9, .2) for s in (-1, 1)]; [capp(m, s * 3.7, 2.4 + q, .4, .7, .5, c, 4) for s, q, c in ((1, 0, "f58ac8"), (-1, .8, "3fd0c8"), (1, 1.4, "f0a050"))]; lantern(m, 0, 6.0, 0, ("ffc868", .95), 2.2, LRB); [lantern(m, s * 1.8, 5.4, 0, ("5ff0e0", .95), 1.2, LRB) for s in (-1, 1)]; [sr(m, s * 3.45, 0, .75, -1, 5) for s in (-1, 1)]


# ---------------------------------------------------------------- Anvilrest and Copperdig
AV = dict(wall="a59cc0", wall2="b0a6ca", roof="4f9f94", trim="d0803f", stone="857ba4", door="b8683a", glass=("ff9a3a", .85))


def dwarf(m, h, c, tool=True):
    k = h / 7; m.box(0, 0, 0, 3.2 * k, 1.0 * k, 2.4 * k, shade(c, -.1), bev=.15 * k); m.on(m.T[0, 3], m.T[1, 3], m.T[2, 3]) if 0 else None
    m.box(0, 1.0 * k, 0, 2.2 * k, 2.6 * k, 1.5 * k, c, taper=-.15 * k, bev=.25 * k); m.box(0, 3.5 * k, 0, 2.7 * k, .9 * k, 1.6 * k, shade(c, .08), bev=.3 * k); m.ball(0, 5.0 * k, .1 * k, .8 * k, shade(c, .05), 9); m.box(0, 2.6 * k, .75 * k, 1.3 * k, 2.3 * k, .5 * k, shade(c, .15), taper=-.12 * k, bev=.2 * k); m.lathe(0, 5.2 * k, 0, [(.95 * k, 0, "d0803f"), (.8 * k, .5 * k, "d0803f"), (.1 * k, 1.1 * k, "d0803f")], 8, smooth=False)
    [m.box(s * 1.45 * k, 1.9 * k, .35 * k, .7 * k, 2.0 * k, .8 * k, c, bev=.2 * k) for s in (-1, 1)]
    if tool: m.box(0, .9 * k, 1.35 * k, .28 * k, 3.0 * k, .28 * k, shade(c, -.2), bev=.05 * k); m.box(0, .9 * k, 1.35 * k, 1.7 * k, .85 * k, .8 * k, "d0803f", bev=.1 * k)


@K("town/anvilrest/hold_gate", 2600)
def _(m, i):
    w = "a096be"; m.arch(16, 13.4, 5, 5.6, 8.6, w, foot=2, point=0, trim="d0803f", seg=8, z=-1); m.box(0, 13.2, -1, 17, 1.0, 5.6, "857ba4", bev=.15); m.prism([(-8, 14.1), (8, 14.1), (0, 18)], -3.0, .8, w); m.box(0, 0, -1.6, 5.8, 8.8, .5, "8a4a30", bev=.05); [m.box(x, .3, -1.3, .25, 8.0, .12, "d0803f", bev=.02) for x in (-2.2, -.9, .9, 2.2)]; [m.box(0, y, -1.25, 5.4, .3, .12, "d0803f", bev=.02) for y in (1, 3.6, 6.2)]
    [m.window(x, 9.8, 1.52, 1.0, 2.2, "857ba4", ("ff8a2a", .95), bars=False) for x in (-5.4, -3.2, 0, 3.2, 5.4)]; m.on(0, 15.2, .85, 0, 1, 90); m.lathe(0, 0, 0, [(1.1, 0, "d0803f"), (1.0, .2, "d0803f")], 8); m.on(); m.box(0, 14.8, 1.0, .3, 1.0, .2, w)
    for s in (-1, 1): m.on(s * 5.9, 0, 2.6); dwarf(m, 9, "b4aace"); m.on(); sb(m, s * 5.4, 0, 2.6, 4.2, -2, 13)
    sb(m, 0, -1.5, 3, .6, -2, 13)


@K("town/anvilrest/hold_wall", 1500)
def _(m, i): w = "a096be"; m.box(0, -1.5, 0, 8.04, 6.4, 2.4, w, taper=.0, bev=.05); m.box(0, 4.7, 0, 8.04, .5, 2.9, "857ba4", bev=.06); [m.box(-3 + 2 * k, 5.1, 1.1, 1.2, .95, .6, w, bev=.08) for k in range(4)]; [m.box(-3 + 2 * k, 6.0, 1.1, 1.3, .16, .7, "d0803f", bev=.04) for k in range(4)]; [m.box(x, -1.5, 1.25, 1.0, 6.3, .5, "8f85ae", bev=.08) for x in (-4, 0)]; [m.box(-2 + 4 * k, 1.8, 1.22, 1.6, 1.6, .1, "d0803f", bev=.04, yaw=0) for k in range(2)]; sb(m, 0, 0, 4.02, 1.4, -1.5, 5.15); sb(m, 0, 1.1, 4.02, .3, 5, 6.2)


@K("town/anvilrest/hold_tower", 1800)
def _(m, i): w = "a096be"; m.lathe(0, 0, 0, [(3.4, -2, "857ba4"), (3.3, .5, "857ba4"), (3.0, .6, w), (2.8, 9.5, w), (3.4, 10.2, "857ba4"), (3.4, 11.4, w), (2.9, 11.4, w), (2.9, 10.8, w)], sides=8); m.lathe(0, 10.8, 0, [(1.0, 0, "857ba4"), (.8, 1.2, w), (1.7, 2.1, "d0803f"), (1.75, 2.4, "d0803f"), (1.4, 2.3, ("ff8a2a", .97))], sides=8); [m.window(math.sin(math.radians(a)) * 2.72, y, math.cos(math.radians(a)) * 2.72, .8, 1.6, "857ba4", ("ff8a2a", .9), yaw=a, bars=False) for a, y in ((22.5, 3), (112.5, 5), (202.5, 3), (292.5, 6), (22.5, 7), (202.5, 7.4))]; sr(m, 0, 0, 3.2, -2, 12)


@K(["town/anvilrest/dwarf_house_a", "town/anvilrest/dwarf_house_b"], 1200)
def _(m, i):
    k = V(i); w, d, h = [(8, 7, 6.2), (7.4, 7, 7.6)][k]; wh = h * .55; m.box(0, -1.6, 0, w + .6, 2.1, d + .6, AV["stone"], bev=.12); m.box(0, .4, 0, w, wh, d, AV["wall"], taper=.25, bev=.18); [m.box(sx * (w / 2 - .3), .4, sz * (d / 2 - .3), 1.2, wh + .1, 1.2, AV["stone"], taper=.12, bev=.12) for sx in (-1, 1) for sz in (-1, 1)]
    m.hip(w, d, h - wh - .3, AV["roof"], y=wh + .4, over=.5, swoop=-.35, rows=5, ridge=.4) if k == 0 else m.gable(w, d, h - wh - .3, AV["roof"], y=wh + .4, over=.5, swoop=-.1, rows=5, gable=AV["wall2"], ridge="d0803f")
    m.door(-1.6 * k, .4, d / 2 - .02, 1.7, 2.3, AV["door"], "d0803f", steps=2, stone=AV["stone"], point=0); [m.window(x, 1.4, d / 2 - .12, 1.1, 1.3, AV["stone"], AV["glass"]) for x in ((-2.5, 2.5) if k == 0 else (1.6,))]; [m.window(s * (w / 2 - .12), 1.4, 0, 1.2, 1.3, AV["stone"], AV["glass"], yaw=90 * s) for s in (-1, 1)]; m.box(w * .28, wh, -d * .2, 1.2, h - wh + .9, 1.2, AV["stone"], bev=.1); m.box(w * .28, h + .9, -d * .2, 1.5, .3, 1.5, "d0803f", bev=.05); m.box(w * .28, h + 1.0, -d * .2, .7, .25, .7, ("ff8a2a", .9)); sb(m, 0, 0, w / 2 + .2, d / 2 + .2, -1.6, h * .8)


@K("town/anvilrest/great_forge", 1800)
def _(m, i):
    w = "a096be"; [m.arch(3.0, 5.6, 1.0, 2.0, 4.2, w, x=x, z=3.4, foot=1.5, point=0, trim="d0803f", seg=8) for x in (-3, 0, 3)]; m.box(0, -1.5, 0, 9, 1.6, 8, "857ba4"); m.box(0, .1, -3.6, 9, 5.5, .8, w); [m.box(s * 4.1, .1, 0, .8, 5.5, 6.6, w) for s in (-1, 1)]; m.box(0, 5.6, 0, 9.6, .6, 8.6, "857ba4", bev=.1); m.hip(9, 8, 2.2, AV["roof"], y=6.1, over=.5, swoop=-.2, rows=5, ridge=.5); m.lathe(-2, 0, -2, [(1.6, 0, "857ba4"), (1.6, 1.2, "857ba4"), (1.3, 1.25, ("ff8a26", .97))], sides=8); m.lathe(-2, 5, -2, [(1.4, 0, w), (1.2, 6, w), (1.6, 6.4, "d0803f"), (1.5, 7, "857ba4"), (1.0, 7.0, ("ff8a26", .9))], sides=8)
    m.box(.8, .12, -1.0, 4.6, .12, .7, ("ffa03a", .98)); m.box(.8, .1, -1.0, 5.0, .35, 1.2, "6a608a", bev=.05); m.box(.8, .3, -1.0, 4.5, .18, .7, ("ffb04a", .98), bev=.02); m.lathe(2.5, 1.0, -2.5, [(.5, 0, "4a4560"), (1.0, .9, "5a5575"), (1.0, 1.4, "5a5575"), (.8, 1.35, ("ffb04a", .98))], 12); sb(m, 0, -3.6, 4.5, .5, -1, 7); [sb(m, s * 4.1, 0, .45, 3.9, -1, 7) for s in (-1, 1)]; [sb(m, x, 3.4, .5, .5, -1, 6) for x in (-1.5, 1.5)]; sr(m, -2, -2, 1.6, 0, 7); sb(m, .8, -1.0, 2.5, .6, 0, .5)


@K("town/anvilrest/hall", 2000)
def _(m, i):
    m.box(0, -1.8, 0, 18.4, 2.4, 12.4, AV["stone"], bev=.15); m.box(0, .6, 0, 17, 4.6, 11, AV["wall"], taper=.2, bev=.2); [m.box(x, .6, s * 5.4, 1.0, 4.7, .8, AV["stone"], taper=.05, bev=.1) for x in (-8, -4.8, 4.8, 8) for s in (-1, 1)]; m.gable(11, 17, 5, AV["roof"], y=5.1, over=.6, swoop=-.12, rows=8, gable=AV["wall2"], ridge="d0803f", yaw=90); m.door(0, .6, 5.42, 2.6, 3.6, AV["door"], "d0803f", steps=3, stone=AV["stone"], point=0); [m.window(x, 1.8, 5.4, 1.5, 1.9, AV["stone"], AV["glass"]) for x in (-6.4, -3.2, 3.2, 6.4)]
    [(m.box(x, 6, -2.5, 1.3, 5.2, 1.3, AV["stone"], bev=.1), m.box(x, 11.2, -2.5, 1.6, .3, 1.6, "d0803f")) for x in (-6, -2, 2, 6)]; [lantern(m, s * 2.2, 3.6, 5.9, ("ff9a3a", .95), 1.3, "857ba4") for s in (-1, 1)]; sb(m, 0, 0, 9, 6, -1.8, 8)


@K("town/anvilrest/bridge", 1500)
def _(m, i): stone_span(m, 24, 5, 0, "a096be", "b4aace", 9, rh=1.1); [m.box(s * 2.35, -1, z, 1.0, 3.4, 1.0, "857ba4", bev=.1) for s in (-1, 1) for z in (-11.6, 0, 11.6)]; [m.lathe(s * 2.35, 2.4, z, [(.3, 0, "d0803f"), (.5, .5, "d0803f"), (.4, .48, ("ff8a2a", .97))], sides=8) for s in (-1, 1) for z in (-11.6, 0, 11.6)]


@K(["town/anvilrest/stairs", "town/rime/stairs"], 1200)
def _(m, i): stairs(m, 4.6, 3 if "anvil" in i else 4, 6 if "anvil" in i else 8, "a096be" if "anvil" in i else "b8d4ec", "857ba4" if "anvil" in i else "dcecfa")


@K(["town/anvilrest/brazier", "town/emberhall/brazier", "town/tombs/brazier", "town/lastlight/brazier", "town/evernight/brazier"], 400)
def _(m, i):
    p = i.split("/")[1]; c, t, f, h = {"anvilrest": ("857ba4", "d0803f", "ff8a2a", 1.9), "emberhall": ("8a8094", "5a4a50", "ff8a2a", 1.5), "tombs": ("e8cc92", GOLD, "ffb04a", 1.5), "lastlight": ("6a7088", "b9c4d8", "7ff0f0", 1.3), "evernight": ("3a3658", "8a84c8", "b06af8", 1.6)}[p]
    m.lathe(0, 0, 0, [(.7, -.4, c), (.7, .15, c), (.35, .3, c), (.3, h * .55, c), (.85, h * .85, t), (.9, h, t), (.75, h * .96, (f, .96))], sides=8); [m.ball(math.sin(k * 2.4) * .4, h * .98, math.cos(k * 2.4) * .4, .22, (f, .96) if k % 2 else ("5a4048", 0.), 6) for k in range(6)]; sr(m, 0, 0, .7, 0, h)


@K("town/anvilrest/statue", 1200)
def _(m, i): m.box(0, -1, 0, 4, 1.8, 3.6, "857ba4", bev=.15); m.on(0, .8, 0); dwarf(m, 6.4, "b4aace"); m.on(); sb(m, 0, 0, 2, 1.8, -1, 7)


LAMPS = {"town/anvilrest/lamp": ("857ba4", "ff9a3a", 3.0), "town/copperdig/lamp": ("8a5a3a", "ffb04a", 2.4), "town/saffra/lamp": ("c8923a", "ffc868", 3.2), "town/stiltmere/lamp": ("4a5040", "8cff5a", 3.6), "town/emberhall/lamp": ("6a3428", "ff9a3a", 3.0), "town/rime/lamp": ("a8c8e4", "8fe8ff", 3.4), "town/gullsrest/lamp": ("3a3f4c", "ffd98a", 3.2), "town/lastlight/lamp": ("6a7088", "7ff0f0", 3.0), "town/evernight/lamp": ("33304e", "b06af8", 3.6)}


@K(list(LAMPS), 320)
def _(m, i):
    c, f, h = LAMPS[i]; bent = .35 if "stilt" in i else 0; m.tube([(0, -.5, 0), (bent * .4, h * .4, 0), (-bent * .3, h * .75, .05), (0, h * .97, .1), (0, h, .5)], .1, c, 7, .06); m.lathe(0, 0, 0, [(.26, -.4, c), (.24, .15, c), (.1, .3, c)], 8)
    if "last" in i or "rime" in i: m.crystal(0, h - .75, .5, .16, .8, f, "ffffff", .95)
    else: lantern(m, 0, h, .5, (f, .97), 1.15, c)
    sr(m, 0, 0, .2, 0, h)


@K("town/copperdig/mine_entrance", 1200)
def _(m, i): m.rock(-3.6, 0, -1, 5, 7.5, 7, "8f7fae", seed=1); m.rock(3.6, 0, -1, 5, 7, 7, "9a88b8", seed=2); m.rock(0, 3.9, -1.4, 7, 4.2, 6, "9484b2", seed=3); m.box(0, 0, -2.4, 4.4, 4.4, .3, "241c38"); [m.box(s * 1.9, -.5, z, .5, 4.4, .5, "a06a40", bev=.06) for s in (-1, 1) for z in (2, -.4)]; [m.box(0, 3.8, z, 4.6, .55, .6, "a06a40", bev=.06) for z in (2, -.4)]; m.box(0, 4.6, 2.3, 2.2, .7, .12, "d8b07a"); [lantern(m, s * 1.5, 3.8, 2.2, ("ffb04a", .95)) for s in (-1, 1)]; [sb(m, s * 3.8, -.6, 1.9, 3.2, -1, 6) for s in (-1, 1)]; sb(m, 0, -2.4, 2.2, .4, -1, 6)


@K("town/copperdig/hut", 700)
def _(m, i): m.box(0, -.5, 0, 4.6, 2.6, 3.6, "a87048", taper=.1); m.gable(4.6, 3.6, 1.7, "7a6a5a", y=2.1, over=.4, rows=4, gable="b87e50"); m.door(0, .1, 1.8, 1.1, 1.8, "6a4a3a", "7a5238"); m.window(1.5, .8, 1.76, .7, .7, "7a5238", ("ffb04a", .8)); [m.box(-1.6 + k * .8, .4 + .5 * (k % 2), 1.84, .8, .18, .06, "c98a58", bev=.01) for k in range(3)]; sb(m, 0, 0, 2.4, 1.9, -.5, 3.4)


@K(["town/copperdig/scaffold_a", "town/copperdig/scaffold_b"], 800)
def _(m, i): posts(m, (-1.8, 0, 1.8), (-1.2, 1.2), 6, "a06a40", .1); [(m.box(0, y, 0, 4.0, .12, 2.7, "c08a58", bev=.02), m.tube([(-1.8, y - 1.9, 1.2), (1.8, y, 1.2)], .06, "8a5a38", 5)) for y in ((2.0, 4.2) if V(i) == 0 else (1.6, 3.4, 5.4))]; [m.tube([(1.2 + q, 0, 1.45), (1.2 + q, 4.6, 1.3)], .05, "8a5a38", 5) for q in (0, .5)]; [m.box(1.45, .4 + k * .42, 1.42, .5, .06, .06, "8a5a38", bev=.01) for k in range(10)]; [sr(m, x, z, .14, 0, 6) for x in (-1.8, 0, 1.8) for z in (-1.2, 1.2)]; lantern(m, -1.4, 4.1, 1.3, ("ffb04a", .95))


@K(["town/copperdig/crane", "town/gullsrest/crane"], 1000)
def _(m, i): c = "a06a40" if "copper" in i else "5a4a48"; m.box(0, -.5, 0, 2.6, .9, 2.6, "857ba4" if "copper" in i else "a8a4b0"); m.box(0, .4, 0, .5, 6.2, .5, c, bev=.05); m.tube([(0, 5.6, -1.2), (0, 6.9, 3.6)], .2, c, 6); m.tube([(0, 2.6, .2), (0, 6.2, 1.9)], .13, c, 6); m.tube([(0, 6.85, 3.5), (0, 2.6, 3.5)], .03, ROPE, 4); m.box(0, 1.8, 3.5, 1.0, .8, 1.0, "c2925c"); wheel(m, .5, 2.0, 0, .9, c); sb(m, 0, 0, 1.3, 1.3, -.5, 6)


@K("town/copperdig/minecart", 300)
def _(m, i): m.box(0, .45, 0, 1.0, .75, 1.6, "7a6a86", taper=-.12, bev=.05); m.box(0, 1.1, 0, 1.3, .1, 1.9, "d0803f", bev=.02); [wheel(m, s * .5, .28, z, .28, IRON) for s in (-1, 1) for z in (-.5, .5)]; [m.rock((k % 3 - 1) * .3, 1.0, (k // 3 - .5) * .6, .5, .42, .5, "c87a4a", top="ffb070", seed=k, seg=6) for k in range(6)]; m.crystal(.1, 1.2, .1, .12, .5, "f06ad0", "ffd0f4", .85); sb(m, 0, 0, .65, .95, 0, 1.2)


@K(["town/copperdig/rails", "town/copperdig/rails_bend"], 200)
def _(m, i): bend = "bend" in i; f = (lambda t: (1.2 * t * t, t * 4 - 2, -30 * t)) if bend else (lambda t: (0, t * 4 - 2, 0)); [m.box(f(t)[0], -.05, f(t)[1], 1.5, .1, .22, "8a5a38", yaw=-f(t)[2], bev=.02) for t in np.linspace(.06, .94, 7)]; [m.tube([(f(t)[0] + s * .45, .1, f(t)[1]) for t in np.linspace(0, 1, 7)], .04, "9a8a9a", 5) for s in (-1, 1)]


@K(["town/copperdig/ore_pile_a", "town/copperdig/ore_pile_b"], 400)
def _(m, i): g = np.random.default_rng(V(i)); [m.rock((g.random() - .5) * 2.4 * (1 - k / 16), k * .07, (g.random() - .5) * 2.0 * (1 - k / 16), .8, .7, .8, ["c87a4a", "8f7fae"][V(i)], seed=k, seg=6) for k in range(14)]; [m.crystal((g.random() - .5) * 1.4, .5, (g.random() - .5) * 1.2, .12, .5, ["ffb070", "f06ad0"][V(i)], "ffffff", .7) for k in range(4)]; sr(m, 0, 0, 1.1, 0, 1)


@K("town/copperdig/candles_a", 200)
def _(m, i): g = np.random.default_rng(3); m.lathe(0, 0, 0, [(.6, -.1, "f4e2b8"), (.5, .12, "fff2d0"), (.1, .2, "fff2d0")], 10); [m.lathe(x, .08, z, [(.07, 0, "fff2d0"), (.06, h, "fff8e0"), (.03, h + .02, ("ffc04a", .97)), (.005, h + .16, ("ffe08a", .98))], 6) for x, z, h in [((g.random() - .5) * .8, (g.random() - .5) * .8, .15 + g.random() * .5) for _ in range(12)]]


# ---------------------------------------------------------------- Saffra
SF = dict(wall="f8e6bc", blue="2a62cc", coral="ff7f5c", saff="ffb636", turq="2ec4c4")


def dome(m, x, y, z, r, c, gold=True, seg=18):
    m.lathe(x, y, z, [(r * .98, 0, shade(c, -.1)), (r * 1.06, r * .3, c), (r * 1.0, r * .62, shade(c, .06)), (r * .72, r * 1.0, shade(c, .12)), (r * .32, r * 1.28, shade(c, .18)), (r * .06, r * 1.5, shade(c, .2)), (.02, r * 1.56, GOLD)], seg); m.lathe(x, y - .15, z, [(r * 1.04, 0, GOLD), (r * 1.06, .2, GOLD)], seg, cap=False)
    if gold: m.lathe(x, y + r * 1.5, z, [(.05, 0, GOLD), (.16, .18, GOLD), (.05, .38, GOLD), (.12, .5, GOLD), (.01, .9, GOLD)], 7)


@K(["town/saffra/dome_house_a", "town/saffra/dome_house_b", "town/saffra/dome_house_c"], 1200)
def _(m, i):
    k = V(i); b = [SF["blue"], "2a8ad0", "3a50b8"][k]; m.box(0, -1.5, 0, 8.2, 1.9, 8.2, "e6cc96", bev=.2); m.box(0, .3, 0, 7.6, 3.6, 7.6, SF["wall"], taper=.25, bev=.5); m.box(0, 3.8, 0, 7.3, .5, 7.3, "f0d8a6", bev=.15)
    if k == 0: dome(m, 0, 4.2, 0, 2.5, b)
    if k == 1: dome(m, -1.4, 4.2, -1.0, 1.8, b); dome(m, 2.2, 4.2, 1.8, 1.1, SF["turq"]); m.box(1.6, 4.2, -1.8, 2.6, 2.2, 2.6, SF["wall"], bev=.3); m.box(1.6, 6.3, -1.8, 2.8, .3, 2.8, "f0d8a6")
    if k == 2: [m.box(sx * 3.2, 4.2, sz * 3.2, .7, .6, .7, SF["wall"], bev=.2) for sx in (-1, 1) for sz in (-1, 1)]; m.cloth(lambda u, v: ((u - .5) * 6, 6.2 - .5 * math.sin(math.pi * u) - .4 * math.sin(math.pi * v), (v - .5) * 5), 8, 5, SF["coral"], "fff0c8", 8); posts(m, (-3, 3), (-2.5, 2.5), 2.1, "a8743c", .07, 4.2); [m.lathe(x, 4.3, z, [(.2, 0, c), (.34, .3, c), (.16, .6, c)], 9) for x, z, c in ((2, 0, "e07a50"), (-1.6, 1.8, "3fa8b8"))]
    m.door(-1.6 * (k == 1), .3, 3.72, 1.5, 2.6, b, "f4d8a0", steps=1, stone="e6cc96", point=.5); [m.window(x, 1.4, 3.66, .9, 1.4, GOLD, ("ffd08a", .6)) for x in ((-2.4, 2.4) if k != 1 else (1.4,))]; [m.window(s * 3.66, 1.4, z, .9, 1.4, GOLD, ("ffd08a", .6), yaw=90 * s) for s in (-1, 1) for z in (-1.6, 1.6)]
    m.box(0, 3.3, 3.72, 6.4, .28, .08, b, bev=.02); [m.tube([(x, 3.7, 3.3), (x, 3.7, 4.1)], .1, "a8743c", 6) for x in (-2.8, -1.4, 0, 1.4, 2.8)]; sb(m, 0, 0, 3.9, 3.9, -1.5, 5.5)


@K(["town/saffra/tent_a", "town/saffra/tent_b", "town/saffra/tent_c"], 800)
def _(m, i):
    c, c2 = [(SF["turq"], "fff4dc"), (SF["saff"], SF["coral"]), ("b84a7a", "ffd98a")][V(i)]; n = 12
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; q = c if k % 2 else c2; mid = (a0 + a1) / 2; P = [[(math.sin(a) * r, y, math.cos(a) * r * .84) for a in (a0, a1)] for r, y in ((3.1, 1.7), (1.9, 2.3), (.8, 3.2), (.05, 4.1))]
        [m.raw(P[j] + P[j + 1], [(0, 1, 2), (1, 3, 2), (0, 2, 1), (1, 2, 3)], shade(q, .06 * j)) for j in range(3)]
        if .6 < mid < 5.7: m.raw([(math.sin(a) * (2.9 + .1 * y), y, math.cos(a) * (2.9 + .1 * y) * .84) for a in (a0, a1) for y in (0, 1.75)], [(0, 2, 1), (1, 2, 3), (0, 1, 2), (1, 3, 2)], shade(q, -.08)); sb(m, math.sin(mid) * 2.95, math.cos(mid) * 2.95 * .84, .75, .12, 0, 2.2, math.degrees(mid))
        m.raw([(math.sin(a) * 3.1, 1.7, math.cos(a) * 3.1 * .84) for a in (a0, a1)] + [(math.sin(mid) * 3.15, 1.35, math.cos(mid) * 3.15 * .84)], [(0, 2, 1), (0, 1, 2)], shade(q, -.1))
    m.lathe(0, 0, 0, [(.08, 0, "a8743c"), (.07, 4.3, "a8743c"), (.14, 4.4, GOLD), (.01, 4.9, GOLD)], 7); m.box(0, .02, 0, 3.6, .04, 3.0, "a83a4a", bev=.01); [m.ball(x, .22, z, .34, cc, 8, .5) for x, z, cc in ((-1.2, -.8, "ffb636"), (-.4, -1.4, "2ec4c4"), (.7, -1.2, "ff7f5c"))]


@K("town/saffra/palace", 2600)
def _(m, i):
    m.box(0, -1.8, 0, 16.4, 2.4, 12.4, "e6cc96", bev=.2); m.box(0, .6, 0, 15, 6, 10.6, SF["wall"], taper=.2, bev=.4); m.box(0, 6.5, 0, 15.2, .6, 10.8, "f0d8a6", bev=.1); dome(m, 0, 7.6, -.4, 3.4, SF["blue"], seg=22); m.lathe(0, 6.8, -.4, [(3.6, 0, SF["wall"]), (3.5, .9, SF["wall"])], 20); [dome(m, s * 5.6, 7.0, 3.2, 1.5, SF["turq"]) for s in (-1, 1)]; [dome(m, s * 5.6, 7.0, -3.4, 1.2, SF["turq"]) for s in (-1, 1)]
    m.arch(6.0, 7.6, 1.6, 3.0, 5.4, "fbeec8", z=5.6, foot=1, point=.6, trim=GOLD, seg=14); m.door(0, .6, 5.3, 2.4, 4.4, SF["blue"], GOLD, steps=3, stone="e6cc96", point=.5); [m.arch(2.6, 5, .6, 1.5, 3.8, "fbeec8", x=x, y=.6, z=5.5, point=.6, trim=SF["blue"], seg=10) for x in (-5.8, 5.8)]; [m.window(x, 1.6, 5.3, 1.1, 2.6, GOLD, ("ffd08a", .6)) for x in (-5.8, 5.8)]; m.box(0, 5.9, 5.34, 14.6, .4, .1, SF["blue"], bev=.02); sb(m, 0, 0, 7.8, 5.6, -1.8, 9); sb(m, 0, 5.8, 3.0, .9, -1, 8)


@K("town/saffra/minaret", 4000)
def _(m, i):
    m.lathe(0, 0, 0, [(2.6, -2, "e6cc96"), (2.5, .5, "e6cc96"), (2.1, .7, SF["wall"]), (1.7, 11, SF["wall"]), (2.3, 11.6, GOLD), (2.4, 12.4, SF["wall"]), (1.4, 12.4, SF["wall"]), (1.3, 14.2, SF["wall"])], 16); [m.lathe(0, y, 0, [(r, 0, SF["blue"]), (r + .06, .15, SF["blue"]), (r - .02, .8, SF["turq"])], 16, cap=False) for y, r in ((3, 2.05), (6, 1.95), (9, 1.84))]; dome(m, 0, 14.2, 0, 1.45, SF["blue"]); m.ball(0, 17.4, 0, .55, ("ffd04a", .85), 12); m.door(0, .5, 2.25, 1.1, 2.2, SF["blue"], GOLD, point=.5); sr(m, 0, 0, 2.3, -2, 16)


@K("town/saffra/bazaar", 1200)
def _(m, i):
    posts(m, (-6.8, -2.3, 2.3, 6.8), (-2.8, 2.8), 4.2, "a8743c", .13)
    for k, (c, c2) in enumerate(((SF["coral"], "fff0c8"), (SF["saff"], "fff6e0"), (SF["turq"], "fff4dc"))): x0 = -6.8 + k * 4.55; m.cloth(lambda u, v, x0=x0, k=k: (x0 + u * 4.5, 4.2 + .3 * (k == 1) - .7 * math.sin(math.pi * u) * .8 - .4 * math.sin(math.pi * v), (v - .5) * 6.0), 8, 6, c, c2, 8, hold="mid")
    for x, z, c in ((-4.6, -1.6, "b84a7a"), (0, -1.6, "2a62cc"), (4.6, -1.6, "e07a50"), (-4.6, 1.6, "2ec4c4"), (4.6, 1.6, "ffb636")):
        m.box(x, 0, z, 3.2, .8, 1.2, "c08a50", bev=.05); m.box(x, .8, z, 3.3, .06, 1.3, c, bev=.01); [m.lathe(x - 1.2 + q * .48, .86, z, [(.05, 0, cc), (.2, .12, cc), (.02, .42, shade(cc, .2))], 8) for q, cc in enumerate(("e0483a", "ffb636", "7ab84a", "b06ae0", "f07a3a", "3fa8b8"))]; sb(m, x, z, 1.65, .65, 0, .9)
    [lantern(m, x, 3.6, 0, ("ffc868", .95), 1.3, "c8923a") for x in (-4.6, 0, 4.6)]; [sr(m, x, z, .16, 0, 4.2) for x in (-6.8, -2.3, 2.3, 6.8) for z in (-2.8, 2.8)]


@K(["town/saffra/awning", "props/awning"], 260)
def _(m, i): L = 5 if "saffra" in i else 3; m.cloth(lambda u, v: ((u - .5) * L, -v * .7 - .2 * math.sin(math.pi * v), v * 1.8), 10, 4, SF["coral"] if L == 5 else "ff7a6a", "fff0c8", 10 if L == 5 else 6); m.tube([(-L / 2, -.7, 1.8), (L / 2, -.7, 1.8)], .03, "a8743c", 4); [m.tube([(s * L / 2, -.7, 1.8), (s * L / 2, -.9, 0)], .03, "a8743c", 4) for s in (-1, 1)]


@K("town/saffra/pool_rim", 500)
def _(m, i): [m.box(-2.55 + k * 1.02, -.6, .16 * ((k - 2.5) ** 2) / 3, 1.06, 1.0, 1.0, ["f8e6bc", "2a62cc"][k % 2], yaw=-(k - 2.5) * 6, bev=.06) for k in range(6)]; sb(m, 0, .1, 3.0, .5, -.6, .4)


@K("town/saffra/gate", 1500)
def _(m, i): m.arch(8, 7.6, 2.2, 4.4, 6.0, SF["wall"], foot=1.5, point=.6, trim=GOLD, seg=14); m.box(0, 7.0, 0, 8.3, .5, 2.5, SF["blue"], bev=.05); [m.lathe(s * 3.7, 0, 0, [(1.2, -1.5, "e6cc96"), (1.1, .5, SF["wall"]), (.95, 7.6, SF["wall"])], 12) for s in (-1, 1)]; [dome(m, s * 3.7, 7.7, 0, 1.0, SF["blue"]) for s in (-1, 1)]; [m.box(-2 + k, 7.6, 0, .6, .7, 1.8, SF["wall"], bev=.15) for k in range(5)]; [sr(m, s * 3.5, 0, 1.25, -1.5, 9) for s in (-1, 1)]


@K("town/saffra/wall", 1200)
def _(m, i): m.box(0, -1.5, 0, 8.05, 5.6, 1.3, SF["wall"], taper=0, bev=.08); m.box(0, 3.3, 0, 8.05, .35, 1.4, SF["blue"], bev=.03); [m.box(-3.4 + k * 1.36, 4.0, 0, .85, .85, .8, SF["wall"], bev=.22) for k in range(6)]; [m.box(x, -1.5, .5, 1.0, 5.2, .7, "f0d8a6", taper=.1, bev=.1) for x in (-4, 0)]; sb(m, 0, 0, 4.02, .7, -1.5, 4.8)


@K("town/saffra/cushions", 160)
def _(m, i): m.box(0, 0, 0, 3.4, .04, 2.8, "a83a4a", bev=.01); m.box(0, .03, 0, 2.9, .03, 2.3, "ffd98a", bev=.01); m.lathe(0, .05, 0, [(.5, .25, GOLD), (.55, .3, GOLD)], 14); m.lathe(0, .05, 0, [(.2, 0, "a8743c"), (.15, .28, "a8743c")], 8); m.lathe(0, .35, 0, [(.1, 0, GOLD), (.14, .12, GOLD), (.04, .28, GOLD)], 8); [m.ball(math.sin(a) * 1.15, .18, math.cos(a) * .95, .36, c, 8, .5) for a, c in zip(np.linspace(.6, 5.8, 6), ("ffb636", "2ec4c4", "ff7f5c", "b84a7a", "2a62cc", "ffb636"))]


# ---------------------------------------------------------------- the tombs
SAND = "ecca8c"


@K("town/tombs/pyramid", 5000)
def _(m, i):
    n = 9
    for k in range(n): w = 34 * (1 - k / n) + .8; m.box(0, -2 if k == 0 else k * 2.45, 0, w, 2.45 + (2 if k == 0 else 0), w, shade(SAND, .04 * (k % 2)), taper=.18, bev=.15)
    m.lathe(0, 22, 0, [(1.7, 0, GOLD), (.02, 2.4, ("ffe08a", .5))], 4, smooth=False); m.box(0, 0, 16.2, 6, 5.4, 2.4, "e0bb7a"); m.door(0, .1, 17.42, 2.6, 4.0, "3f5a9a", GOLD, point=0); [m.box(0, 4.4 + .5 * q, 17.4, 5.4 - q, .4, .3, [SF["blue"], GOLD][q % 2]) for q in range(2)]; sb(m, 0, 0, 17.4, 17.4, -2, 8); sb(m, 0, 16.4, 3, 1.3, 0, 6)


@K("town/tombs/temple_gate", 2600)
def _(m, i):
    for s in (-1, 1): m.on(s * 5.8, 0, 0); m.box(0, -1.5, 0, 6.6, 14.2, 5.4, SAND, taper=.75, bev=.15); m.box(0, 12.4, 0, 6.0, .8, 4.8, GOLD, bev=.1); [m.box(0, 2.4 + q * 3.2, 2.62 - .16 * q, 2.6, 2.4, .2, [SF["blue"], "3fa8b8", "c4603a"][q], bev=.05) for q in range(3)]; [m.box(0, 2.8 + q * 3.2, 2.74 - .16 * q, .5, 1.6, .14, GOLD, bev=.04) for q in range(3)]; m.on(); sb(m, s * 5.8, 0, 3.0, 2.6, -1.5, 12); figure_at(m, s * 4.4, 4.2, 5.4, "f0d49a")
    m.box(0, 7.4, 0, 6.6, 2.2, 3.6, shade(SAND, .06), bev=.1); m.box(0, 9.5, 0, 7.0, .6, 4.2, SF["blue"], bev=.08); m.lathe(0, 0, 0, [], 3) if 0 else m.ball(0, 8.5, 1.8, .9, ("ffd04a", .6), 12, sz=.25); [m.raw([(s * .8, 8.5, 1.9), (s * 3.2, 8.9, 1.9), (s * 2.8, 8.1, 1.9)], [(0, 1, 2), (0, 2, 1)], GOLD) for s in (-1, 1)]


def figure_at(m, x, z, h, c): t = m.T.copy(); m.T = t @ M().on(x, 0, z).T; m.box(0, -1, 0, h * .36, 1.4, h * .36, shade(c, -.1)); m.T = m.T @ M().on(0, .4, 0).T; figure(m, h * .92, c, arm="in"); m.lathe(0, h * .72, 0, [(h * .09, 0, SF["blue"]), (h * .11, h * .05, GOLD), (h * .03, h * .17, SF["blue"])], 8); m.T = t; sr(m, x, z, h * .2, -1, h)


@K("town/tombs/hall_column", 1500)
def _(m, i): m.lathe(0, 0, 0, [(1.4, -1, SAND), (1.4, .5, SAND), (.95, .7, shade(SAND, .05)), (.9, 3, SF["blue"]), (.92, 3.6, GOLD), (.85, 7.4, SAND), (.9, 7.8, SF["blue"]), (1.5, 9.2, "3fa87a"), (1.55, 9.5, GOLD), (1.2, 9.5, SAND), (1.2, 10, SAND)], 12); sr(m, 0, 0, 1.1, -1, 10)


@K("town/tombs/hall_wall", 1500)
def _(m, i): m.box(0, -1.5, 0, 8.05, 10, 1.6, SAND, taper=0, bev=.1); m.box(0, 8.4, 0, 8.05, .6, 2.0, GOLD, bev=.08); [m.box(-3 + q * 2, 1.4, .82, 1.4, 4.6, .12, shade(SAND, -.08), bev=.03) for q in range(4)]; [m.box(-3 + q * 2, 1.8 + 1.1 * r, .9, .8 - .2 * (r % 2), .55, .1, [SF["blue"], "3fa8b8", "c4603a", GOLD][(q + r) % 4], bev=.03) for q in range(4) for r in range(4)]; sb(m, 0, 0, 4.02, .9, -1.5, 9)


@K("town/tombs/throne", 900)
def _(m, i): m.box(0, -.5, 0, 6, 1.1, 5, SAND, bev=.1); m.box(0, .6, -.4, 4.4, .6, 3.6, shade(SAND, .08), bev=.08); m.box(0, 1.2, -.6, 2.2, 1.1, 1.8, GOLD, bev=.1); m.box(0, 1.2, -1.5, 2.6, 4.2, .5, GOLD, taper=.2, bev=.1); [m.box(s * 1.2, 1.2, -.4, .4, 1.8, 2.0, SF["blue"], bev=.08) for s in (-1, 1)]; m.on(0, 5.2, -1.5, 0, 1, 90); m.lathe(0, -.2, 0, [(1.3, 0, GOLD), (1.25, .35, ("ffd04a", .75))], 20); m.on(); sb(m, 0, 0, 3, 2.5, -.5, .6); sb(m, 0, -.4, 2.2, 1.8, 0, 1.2); sb(m, 0, -1.0, 1.4, .9, 0, 5)


@K("town/tombs/sphinx", 2000)
def _(m, i): c = "f0d090"; m.box(0, -1.5, 0, 6, 2.6, 14, SAND, bev=.2); m.box(0, 1.1, -1.5, 4, 3.2, 9, c, taper=.3, bev=.9); [m.box(s * 1.5, 1.1, 4.6, 1.2, 1.3, 5, c, bev=.4) for s in (-1, 1)]; m.box(0, 1.1, 2.4, 3.6, 4.0, 2.6, c, taper=.3, bev=.7); m.ball(0, 6.0, 3.0, 1.35, shade(c, .08), 12, 1.15); m.lathe(0, 4.4, 2.5, [(1.9, 0, SF["blue"]), (1.75, 1.6, SF["blue"]), (1.35, 2.8, GOLD), (.3, 3.4, SF["blue"])], 12, ry=.8); [m.ball(s * .45, 6.2, 4.2, .17, ("5ff0e8", .9), 7) for s in (-1, 1)]; sb(m, 0, 0, 3, 7, -1.5, 1.1); sb(m, 0, -.6, 2.1, 5, 1, 5)


@K("town/tombs/obelisk", 2000)
def _(m, i): m.box(0, -1, 0, 2.6, 1.8, 2.6, SAND, bev=.1); m.box(0, .8, 0, 1.6, 9.0, 1.6, "f4dca4", taper=.3, bev=.05); m.lathe(0, 9.8, 0, [(.75, 0, GOLD), (.01, 1.5, ("ffe08a", .7))], 4, smooth=False, a0=45, a1=405); [m.box(0, 1.8 + q * 1.5, .78 - .05 * q, .55, .8, .08, [SF["blue"], "3fa8b8"][q % 2], bev=.02) for q in range(5)]; sb(m, 0, 0, 1.3, 1.3, -1, .8); sb(m, 0, 0, .8, .8, 0, 10)


@K("town/tombs/guard_statue", 1200)
def _(m, i): figure_at(m, 0, 0, 6, "f0d49a"); m.box(.9, .4, .9, .12, 5.4, .12, GOLD, bev=.02); m.box(.9, 5.4, .9, .5, .9, .1, GOLD, bev=.03)


# ---------------------------------------------------------------- Stiltmere
SM = dict(wood="7f8a68", dark="4a5040", reed="b8a860", glow=("b8ff6a", .9))


def crooked_roof(m, r, h, y, c, bend=.5, seg=9, x=0, z=0, rows=7, turn=0):
    b = math.radians(turn); P = lambda t: (x + math.sin(b) * bend * h * t ** 2.2, z + math.cos(b) * bend * h * t ** 2.2)
    for k in range(rows):
        t0, t1 = k / rows, (k + 1) / rows; f = lambda t: r * (1 - t) ** 1.35 + .04; q = shade(c, .08 * math.sin(k * 2.2) + .02 * k); V_ = []; C = []
        for t, R, dy, cc in ((t0, f(t0) - .15, -.16, shade(q, -.35)), (t0, f(t0) + .1, -.02, q), (t1, f(t1), .02, shade(q, -.12))):
            px, pz = P(t)
            for j in range(seg): a = 2 * math.pi * (j + .3 * k) / seg; V_.append((px + math.sin(a) * R * (1 + .07 * math.sin(j * 3 + k)), y + h * t + dy, pz + math.cos(a) * R)); C.append(lin(cc))
        m.raw(V_, [q2 for u in range(2) for j in range(seg) for q2 in ((u * seg + j, u * seg + (j + 1) % seg, (u + 1) * seg + j), (u * seg + (j + 1) % seg, (u + 1) * seg + (j + 1) % seg, (u + 1) * seg + j))], np.array(C))
    px, pz = P(1); m.tube([(px, y + h * .97, pz), (px + math.sin(b) * .5, y + h * 1.05, pz + math.cos(b) * .5)], .06, shade(c, -.3), 5, .02)


@K(["town/stiltmere/stilt_house_a", "town/stiltmere/stilt_house_b", "town/stiltmere/stilt_house_c"], 1200)
def _(m, i):
    k = V(i); F = 2.4; w, d, h = [(5.0, 5.0, 3.0), (5.6, 4.6, 2.7), (4.2, 4.2, 4.4)][k]; m.box(0, F - .25, 0, 7, .25, 7, SM["wood"], bev=.04); sb(m, 0, 0, 3.5, 3.5, F - .5, F); feet(m, 6.6, 6.6, SM["dark"], 3, 4, .2); [m.lathe(x, -4, z, [(.2, 0, SM["dark"]), (.17, 6.3, SM["dark"])], 7) for x in (0,) for z in (-3, 3)]
    m.on(0, F, -.6, 0, 1, 0, [3, -2, 4][k]); m.box(0, 0, 0, w, h, d, "93a07a", taper=-.15 if k != 2 else -.25, bev=.08); [m.box(sx * w / 2, 0, sz * d / 2, .24, h + .1, .24, SM["dark"], bev=.03) for sx in (-1, 1) for sz in (-1, 1)]; [m.box(0, h * q, d / 2 + .06 + .15 * q, w + .1, .1, .08, SM["wood"], bev=.01) for q in (.3, .62, .95)]
    m.door([0, 1.3, -.4][k], 0, d / 2 + .1, 1.1, 2.1, "5a7a4a", SM["dark"], point=0); m.window([1.6, -1.2, 1.2][k], 1.0, d / 2 + .1, .9, 1.0, SM["dark"], ("d8ff7a", .8), round_=k == 2); [m.window(s * (w / 2 + .1), 1.0 + (1.6 if k == 2 else 0), 0, .9, 1.0, SM["dark"], ("d8ff7a", .8), yaw=90 * s) for s in (-1, 1)]
    if k == 1: crooked_roof(m, 3.3, 3.4, h, SM["reed"], .25, x=-1.0, turn=-90); crooked_roof(m, 2.4, 2.9, h, "a89a58", .3, x=1.8, z=.4, turn=90)
    else: crooked_roof(m, [4.0, 0, 3.4][k], [4.0, 0, 4.6][k], h, SM["reed"] if k == 0 else "a0985e", [.35, 0, .4][k], turn=[60, 0, -70][k])
    m.on(); lantern(m, 2.6, F + 2.6, 3.0, SM["glow"], 1.1, SM["dark"]); m.lathe(2.6, F, 3.1, [(.08, 0, SM["dark"]), (.06, 2.7, SM["dark"])], 6); sb(m, 0, -.6, w / 2 + .1, d / 2 + .1, F, F + h + 2)


@K("town/stiltmere/witch_hut", 1500)
def _(m, i):
    [m.tube([(math.sin(a) * 1.4, 3.2, math.cos(a) * 1.4), (math.sin(a) * 3.2, 3.6, math.cos(a) * 3.2), (math.sin(a) * 4.0, 1.4, math.cos(a) * 4.0), (math.sin(a) * 3.8, -.6, math.cos(a) * 3.8)], .42, "6a5a58", 8, .2) for a in (.6, 1.9, 3.3, 4.6, 5.6)]; [sr(m, math.sin(a) * 3.9, math.cos(a) * 3.9, .5, -1, 2.4) for a in (.6, 1.9, 3.3, 4.6, 5.6)]
    m.lathe(0, 2.6, 0, [(.6, 0, "5a4a50"), (2.3, .8, "6a5a58"), (2.5, 1.2, "7a6a5a")], 9); m.on(0, 3.6, 0, 0, 1, 0, 5); m.box(0, 0, 0, 3.8, 2.8, 3.6, "8a8068", taper=-.2, bev=.1); m.window(0, .8, 1.98, 1.7, 1.6, "4a3f48", ("c8ff5a", .95)); crooked_roof(m, 3.3, 4.0, 2.8, "6f6a88", .55, turn=75); m.on(); [m.lathe(x, 5.0, z, [(.02, -.5, ROPE), (.14, -.4, "e8dcc0"), (.12, -.1, "e8dcc0"), (.02, 0, ROPE)], 6) for x, z in ((1.9, 2.1), (-1.8, 2.2))]; lantern(m, -2.2, 5.9, 2.0, SM["glow"], 1.4, SM["dark"]); m.solids.append(["r", 0, 0, 3.0, 2.6, 9])


@K("town/stiltmere/shrine", 2000)
def _(m, i):
    c = "6fa08a"; [m.box(0, -1.5 if q == 0 else .5 * q, 0, 12 - q * 1.6, 2.0 if q == 0 else .5, 12 - q * 1.6, shade(c, -.1 + .06 * q), bev=.1) for q in range(3)]; [sb(m, 0, 0, 6 - q * .8, 6 - q * .8, -1.5, .5 * (q + 1)) for q in range(3)]
    for sx in (-1, 1):
        for sz in (-1, 1): m.lathe(sx * 3.6, 1.5, sz * 3.6, [(.8, 0, c), (.6, .4, c), (.55, 4.2, shade(c, .08)), (.85, 4.7, "8fc0a4"), (.85, 5.0, c)], 9); sr(m, sx * 3.6, sz * 3.6, .7, 1, 7)
    m.box(0, 6.4, -1, 9, .8, 6.6, shade(c, .06), bev=.12); m.box(2.6, 6.9, -1, 2.4, .7, 5, "8fc0a4", bev=.1)
    for k, a in enumerate((-.6, 0, .6)): m.tube([(a * 1.2, 1.5, -2.6), (a * 2.4, 4.0, -2.8), (a * 3.6, 5.8 + (k == 1), -1.6), (a * 3.2, 5.6 + (k == 1), -.2)], .5, "4f9a7a", 9, .3); m.ball(a * 3.2, 5.6 + (k == 1), .1, .6, "5fae8a", 9, .8, sz=1.4); [m.ball(a * 3.2 + s * .3, 5.85 + (k == 1), .5, .11, ("d8ff5a", .95), 6) for s in (-1, 1)]
    m.box(0, 1.5, .4, 3.2, 1.1, 1.6, "8fc0a4", bev=.1); m.box(0, 2.58, .4, 2.6, .06, 1.1, ("7ff0c8", .85)); sb(m, 0, -1.4, 2.4, 2.4, 1, 6)


def pole_deck(m, w, L, y, posts_, rail=True):
    [m.box(0, y - .1, -L / 2 + L * (k + .5) / int(L / .5), w * (1 + .04 * math.sin(k * 2.3)), .1, .46, shade(SM["wood"], .10 * math.sin(k * 1.9)), bev=.015) for k in range(int(L / .5))]; [m.lathe(sx * (w / 2 - .1), -4, z, [(.13, 0, SM["dark"]), (.11, 4 + y + (.9 if sx == 1 and rail else .1), SM["dark"])], 6) for sx in (-1, 1) for z in posts_]; sb(m, 0, 0, w / 2, L / 2, y - .4, y)
    if rail: m.tube([(w / 2 - .1, y + .85, z) for z in np.linspace(-L / 2, L / 2, 6)], .045, SM["wood"], 5)


@K("town/stiltmere/walkway", 400)
def _(m, i): m.on(0, 0, 0, 90); pole_deck(m, 2.2, 6.0, 1.2, (-2.6, 0, 2.6)); m.on(); m.solids = [["b", 0, 0, 0, 3.02, 1.1, .8, 1.2]]      # a little over the next one, as the decks: who stood still on the seam fell through


@K("town/stiltmere/walkway_corner", 400)
def _(m, i): pole_deck(m, 2.6, 2.6, 1.2, (-1.1, 1.1), False)


@K(["town/stiltmere/jetty", "town/gullsrest/jetty"], 400)
def _(m, i):
    if "stilt" in i: pole_deck(m, 2.4, 6.0, .6, (-2.6, 0, 2.6), False)
    else: m.on(0, 0, 0, 90); deck(m, 8, 2.4, 0, "a89a90", "none") ; m.on(); m.solids = [["b", 0, 0, 0, 4.02, 1.2, -.4, 0]]; [m.lathe(x, -7, z, [(.18, 0, "3a3f4c"), (.16, 7.4 if x in (-3.6, 3.6) else 6.9, "5a5560")], 7) for x in (-3.6, 0, 3.6) for z in (-1.05, 1.05)]


@K(["town/stiltmere/lizard_hut_a", "town/stiltmere/lizard_hut_b"], 900)
def _(m, i): m.lathe(0, 0, 0, [(2.6, .5, "8a7a50"), (2.6, .7, "a89458")], 11); posts(m, (-1.7, 1.7), (-1.7, 1.7), .6, SM["dark"], .15); m.lathe(0, .7, 0, [(2.1, 0, "b8a860"), (2.25, 1.6, "c4b46a")], 11, a0=25, a1=335, cap=False); crooked_roof(m, 3.0, 3.0, 2.2, "8fa850" if V(i) else "a89a50", .15, 11); [m.tube([(s * 1.1, .7, 2.0), (s * 1.2, 2.3, 2.3), (s * .4, 3.1, 2.5)], .13, "f0e8d0", 6, .03) for s in (-1, 1)]; lantern(m, 0, 2.6, 2.3, SM["glow"], .9, SM["dark"]); sr(m, 0, 0, 2.4, -.5, 3.4)


@K("town/stiltmere/lizard_totem", 700)
def _(m, i): m.lathe(0, 0, 0, [(.45, -.5, "5a7a4a"), (.4, 1.2, "7a9a58"), (.5, 1.3, "c4603a"), (.4, 1.6, "7a9a58"), (.42, 2.8, "7a9a58")], 9); m.box(0, 2.8, .3, .8, .5, 1.7, "8fb060", bev=.1); m.box(0, 3.35, .2, .8, .4, 1.5, "8fb060", bev=.1); m.box(0, 3.28, .4, .5, .1, 1.2, ("b8ff6a", .95)); [m.ball(s * .3, 3.85, -.1, .16, ("ffe04a", .9), 7) for s in (-1, 1)]; [m.raw([(s * .4, 1.6, 0), (s * 1.2, 2.3, 0), (s * .45, 2.0, 0)], [(0, 1, 2), (0, 2, 1)], ["e0483a", "ffb636"][s > 0]) for s in (-1, 1)]; sr(m, 0, 0, .5, 0, 4)


# ---------------------------------------------------------------- Emberhall and the giants
EM = dict(wall="8a3c2e", wall2="9a4a36", roof="eef4fc", trim="d89a4a", stone="8a8094", door="c87a3a", glass=("ffb04a", .85))


def beast_head(m, x, y, z, yaw, c, s=1.): t = m.T.copy(); m.T = t @ M().on(x, y, z, yaw, s).T; m.tube([(0, -.6, -.6), (0, .3, 0), (0, .9, .5), (0, .8, 1.2)], .28, c, 7, .16); m.ball(0, .85, 1.15, .3, c, 7, .8, sz=1.6); [m.ball(q * .2, 1.0, 1.1, .07, ("ffd04a", .9), 5) for q in (-1, 1)]; [m.tube([(q * .15, 1.0, .8), (q * .4, 1.5, .4)], .07, shade(c, .3), 5, .02) for q in (-1, 1)]; m.T = t


@K("town/emberhall/great_hall", 4000)
def _(m, i):
    # 26 along x, 13 deep: the ridge along x, the door in the long front, one walks in; the hall within 24 x 11
    w, d, h = 26, 13, 14; m.box(0, -2, 0, w + 1, 2.3, d + 1, EM["stone"], bev=.2); m.box(0, .3, 0, w - .4, .1, d - .4, "a86a40", bev=.02); wh = 5.2
    m.box(0, .3, -d / 2 + .3, w, wh, .6, EM["wall"]); [m.box(s * (w / 2 - .3), .3, 0, .6, wh, d, EM["wall"]) for s in (-1, 1)]; [m.box(s * 7.8, .3, d / 2 - .3, 10.4, wh, .6, EM["wall"]) for s in (-1, 1)]; m.box(0, 4.6, d / 2 - .3, 5.4, .9, .6, EM["wall"])
    for x in np.linspace(-12.6, 12.6, 9):
        for s in (-1, 1):
            if abs(x) < 2.5 and s == 1: continue
            m.box(x, -.5, s * (d / 2 + .05), .7, wh + 1.0, .6, "6a2c24", bev=.08)
    m.gable(d, w, h - wh - .5, EM["roof"], y=wh + .3, over=1.1, swoop=.35, rows=11, thick=.4, gable=EM["wall2"], ridge="6a2c24", yaw=90)
    for x in (-8.4, -4.2, 4.2, 8.4):
        for z in (-2.6, 2.6): m.lathe(x, .4, z, [(.5, 0, "6a2c24"), (.4, .5, "a85a3a"), (.36, 5.5, "a85a3a"), (.6, 6.4, "d89a4a"), (.45, 8.4, "a85a3a")], 9); sr(m, x, z, .45, 0, 9)
    for s in (-1, 1): beast_head(m, s * (w / 2 + .9), h - .3, 0, 90 * s, "6a2c24", 1.5); m.box(s * 3.0, .3, d / 2 + .2, .8, 5.2, 1.0, "d89a4a", bev=.12); beast_head(m, s * 3.0, 5.3, d / 2 + .3, 0, "d89a4a", 1.2)
    m.gable(6.4, 3.0, 2.4, EM["roof"], y=5.6, over=.5, rows=5, gable=EM["wall2"], ridge="6a2c24", z=d / 2 + .6); [m.window(x, 1.6, d / 2 + .02, 1.2, 1.9, "6a2c24", EM["glass"]) for x in (-10.6, -7.4, -4.6, 4.6, 7.4, 10.6)]
    m.box(0, .4, 0, 11, .3, 1.8, "8a8094", bev=.08); m.box(0, .6, 0, 10, .2, 1.1, ("ff8a2a", .97), bev=.05); [m.tube([(x - .4, .75, -.3), (x + .4, .9, .3)], .14, "5a3a30", 6) for x in np.linspace(-4.6, 4.6, 9)]
    sb(m, 0, 0, w / 2 + .5, d / 2 + .5, -2, .4); ss(m, 0, d / 2 + 1.2, 2.6, .7, -.05, .4); sb(m, 0, -d / 2 + .3, w / 2, .45, 0, 9); [sb(m, s * (w / 2 - .3), 0, .45, d / 2, 0, 9) for s in (-1, 1)]; [sb(m, s * 7.8, d / 2 - .3, 5.2, .45, 0, 9) for s in (-1, 1)]; sb(m, 0, 0, 5.5, .95, .3, .85)


@K(["town/emberhall/longhouse_a", "town/emberhall/longhouse_b"], 1500)
def _(m, i):
    k = V(i); house(m, 13 if k == 0 else 12, 7, 7, EM, doorx=-2.5 if k == 0 else 1.5, floors=1, along="x", seed=21 + k, roofh=4.1, chimney=1, swoop=.3); [beast_head(m, s * 7.3 if k == 0 else s * 6.8, 7.0, 0, 90 * s, "6a2c24", .9) for s in (-1, 1)]; [m.box(x, -.5, 3.5, .5, 3.6, .3, "6a2c24", bev=.05) for x in (-5.8, -.4, 3.6, 5.8)]; [m.ball(x, 0, 4.0, 1.0, "f4f8ff", 8, .4) for x in (-5, 4.6)]


@K(["town/emberhall/watchtower", "town/lastlight/watchtower"], 1800)
def _(m, i):
    e = "ember" in i; c = "7a3828" if e else "8a7a80"; posts(m, (-1.7, 1.7), (-1.7, 1.7), 7.2, c, .2); [m.tube([(-1.7, y, s * 1.7), (1.7, y + 2.4, s * 1.7)], .09, shade(c, -.1), 5) for y in (.4, 3.4) for s in (-1, 1)]; [m.tube([(s * 1.7, y, 1.7), (s * 1.7, y + 2.4, -1.7)], .09, shade(c, -.1), 5) for y in (.4, 3.4) for s in (-1, 1)]; m.box(0, 6.0, 0, 4.4, .2, 4.4, shade(c, .15)); [m.box(x, 6.2, z, w, 1.1, d, shade(c, .08)) for x, z, w, d in ((0, 2.1, 4.4, .12), (0, -2.1, 4.4, .12), (2.1, 0, .12, 4.4), (-2.1, 0, .12, 4.4))]; m.hip(4, 4, 2.2, "eef4fc" if e else "3a4070", y=8.0, over=.6, rows=5, ridge=0); [m.tube([(x, 0, 2.05), (x, 6.6, 1.95)], .06, c, 5) for x in (-.3, .3)]; [m.box(0, .3 + .42 * q, 2.05, .6, .07, .07, c, bev=.01) for q in range(15)]
    (lantern(m, 0, 8.0, 0, ("ff9a3a", .95), 2., DARK) if e else m.crystal(0, 10.0, 0, .35, 1.8, "4fd8e0", "d8fff8", .95)); [sr(m, x, z, .28, 0, 7) for x in (-1.7, 1.7) for z in (-1.7, 1.7)]


@K("town/emberhall/giants_hall", 4000)
def _(m, i):
    w, d, h = 30, 18, 17; c = "7a86a8"; m.box(0, -2, -.5, w, 2.2, d - 1, "8a94b0", bev=.3); [m.rock(s * (w / 2 - 1.5), -1, z, 5, 9.5, 5, c, top="dfeaf8", seed=int(z + 20 + s)) for s in (-1, 1) for z in (-7, -2.5, 2, 6.5)]; [m.rock(x, -1, -8.4, 5.5, 9.5, 4, c, top="dfeaf8", seed=int(x + 50)) for x in np.linspace(-11, 11, 6)]; [m.rock(s * 9.5, -1, 8.2, 8, 9, 3.4, c, top="dfeaf8", seed=70 + s) for s in (-1, 1)]
    m.gable(d - 1, w - 2, 8.5, "e8f0fa", y=8.4, over=1.4, swoop=.3, rows=9, thick=.7, gable="6a4a44", ridge="5a3a34", yaw=90); [m.lathe(s * 5.2, -1, 8.8, [(1.0, 0, "5a3a34"), (.85, 9.5, "7a4a3a"), (1.2, 10, "d89a4a")], 9) for s in (-1, 1)]; m.box(0, 8.6, 8.8, 12.5, 1.5, 1.6, "7a4a3a", bev=.2)
    for s in (-1, 1): m.on(s * 10, 5.6, 10.0, 0, 1, 90); m.lathe(0, 0, 0, [(2.6, 0, "5a6a90"), (2.5, .4, "8fa8d0"), (.7, .5, "8fa8d0"), (.6, 1.0, GOLD)], 16); m.on(); beast_head(m, s * (w / 2 + .2), 16.0, 0, 90 * s, "5a3a34", 2.4); sb(m, s * (w / 2 - 2), -.5, 2.4, 9, -2, 14); sb(m, s * 9.9, 8.3, 4.2, 1.6, -2, 12)
    sb(m, 0, -8.4, 15, 1.9, -2, 14); m.box(0, .0, 0, 8, .5, 2.4, "8a94b0", bev=.1); m.box(0, .4, 0, 7, .25, 1.5, ("5fc8ff", .9), bev=.05)


@K("town/emberhall/gate", 1500)
def _(m, i): [(m.box(s * 2.9, -1, 0, 1.1, 7, 1.1, "7a3828", bev=.12), beast_head(m, s * 2.9, 6.0, .2, 0, "d89a4a", 1.5), sb(m, s * 2.9, 0, .65, .65, -1, 6)) for s in (-1, 1)]; m.box(0, 5.0, 0, 7.2, .7, .9, "8a4232", bev=.1); m.box(0, 4.2, 0, 6, .3, .5, "6a2c24", bev=.05); m.gable(1.6, 7.4, 1.0, "eef4fc", y=5.7, over=.4, rows=4, yaw=90); [lantern(m, s * 1.6, 4.2, 0, ("ff9a3a", .95), 1.4) for s in (-1, 1)]


@K("town/emberhall/totem", 900)
def _(m, i): m.lathe(0, 0, 0, [(.45, -.6, "6a2c24"), (.42, 3.8, "8a4232")], 9); [m.lathe(0, y, 0, [(.44, 0, "d89a4a"), (.5, .1, "d89a4a"), (.44, .25, "d89a4a")], 9, cap=False) for y in (.6, 1.8, 3.0)]; beast_head(m, 0, 4.1, 0, 0, "8a4232", 1.4); [m.ball(s * .22, 2.4, .38, .1, ("ffb04a", .85), 6) for s in (-1, 1)]; sr(m, 0, 0, .5, 0, 5)


@K("town/emberhall/sled", 200)
def _(m, i): [m.tube([(s * .6, .1, -1.7), (s * .6, .1, 1.2), (s * .6, .5, 1.9), (s * .6, .8, 1.8)], .06, "6a2c24", 6) for s in (-1, 1)]; m.box(0, .35, -.2, 1.3, .1, 3.0, "a86a40", bev=.02); m.box(0, .45, -.9, 1.1, .6, 1.0, "c2925c", bev=.04); m.ball(0, .65, .5, .6, "e8e0d8", 8, .5, sz=1.4); sb(m, 0, 0, .7, 1.8, 0, .9)


@K("town/emberhall/giant_tent", 1800)
def _(m, i): [m.tube([(math.sin(a) * 4.4, -.5, math.cos(a) * 4.4), (-math.sin(a) * .8, 8.6, -math.cos(a) * .8)], .24, "7a5a48", 7, .12) for a in np.linspace(.35, 5.93, 8)]; [m.raw([(math.sin(a0) * 4.2, 0, math.cos(a0) * 4.2), (math.sin(a1) * 4.2, 0, math.cos(a1) * 4.2), (math.sin(a1) * .5, 7.2, math.cos(a1) * .5), (math.sin(a0) * .5, 7.2, math.cos(a0) * .5)], [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)], ["b08a6a", "d8c8b8", "9a7458"][k % 3]) for k, (a0, a1) in enumerate(zip(np.linspace(.42, 5.86, 9)[:-1], np.linspace(.42, 5.86, 9)[1:]))]; [m.tube([(s * 1.9, -.4, 4.2), (s * 2.3, 3.2, 4.6), (s * .8, 5.0, 4.4)], .3, "f0e8d8", 8, .06) for s in (-1, 1)]; [sb(m, math.sin(a) * 3.6, math.cos(a) * 3.6, 1.6, .5, -.5, 6, math.degrees(a)) for a in np.linspace(.9, 5.38, 7)]


@K("town/emberhall/giant_table", 700)
def _(m, i): m.box(0, 1.7, 0, 6, .4, 3, "8a5a40", bev=.08); [m.box(x, -.3, 0, .7, 2.0, 2.4, "6a4434", bev=.1) for x in (-2.2, 2.2)]; m.ball(-1, 2.5, 0, .7, "c8683a", 9, .7, sx=1.5); m.lathe(1.4, 2.1, .3, [(.4, 0, "b8a890"), (.45, 1.0, "d0c0a8"), (.36, .95, "8a5a30")], 9); sb(m, 0, 0, 3, 1.5, 0, 2.1)


# ---------------------------------------------------------------- Rime
RM, RI = "b4cce8", "e4f2fe"


def icicles(m, x0, x1, y, z, n, seed=0): g = np.random.default_rng(abs(int(seed))); [m.lathe(x0 + (x1 - x0) * (k + .5) / n, y - q, z, [(.02, 0, ("c8f4ff", .4)), (.14, q, ("e8fbff", .25))], 5) for k in range(n) for q in (.4 + g.random() * 1.1,)]


@K("town/rime/wall", 3000)
def _(m, i): m.box(0, -2, 0, 12.05, 10.4, 2.6, RM, bev=.1); m.box(0, 8.3, 0, 12.05, .5, 3.1, RI, bev=.15); [m.lathe(-5 + 2 * k, 8.7, 1.1, [(.6, 0, RI), (.35, .9, "c8e4fa"), (.02, 2.0 + .5 * (k % 2), ("d8f6ff", .3))], 5, smooth=False) for k in range(6)]; icicles(m, -6, 6, 8.3, 1.55, 14, 2); [m.box(x, -2, 1.3, 1.1, 10, .8, "a0bcdc", taper=.12, bev=.1) for x in (-6, 0)]; [m.box(-4.5 + 3 * k, 2.5 + (k % 2), 1.32, 1.2, .5, .1, RI, bev=.03) for k in range(4)]; sb(m, 0, 0, 6.02, 1.5, -2, 8.8)


@K("town/rime/tower", 5000)
def _(m, i): m.lathe(0, 0, 0, [(5.6, -2, "94b0d4"), (5.2, .6, RM), (4.0, 6, RM), (3.4, 15, RM), (4.2, 16.4, RI), (4.3, 17.4, RI), (3.3, 17.6, RM), (3.1, 19, RM)], sides=10); m.lathe(0, 19, 0, [(3.9, -.3, RI), (3.4, .6, RI), (1.6, 4.6, ("c8ecff", .15)), (.02, 9, ("e8fcff", .45))], sides=8); [m.lathe(math.sin(a) * 4.1, 17.2, math.cos(a) * 4.1, [(.5, 0, RI), (.02, 3, ("d8f6ff", .4))], 5, smooth=False) for a in np.linspace(0, 6.283, 8)[:-1]]; [m.window(math.sin(math.radians(a)) * (4.6 - y * .085), y, math.cos(math.radians(a)) * (4.6 - y * .085), .8, 2.4, RI, ("5fc8ff", .95), yaw=a, bars=False) for a, y in ((18, 4), (90, 7), (162, 10), (234, 5), (306, 12), (54, 13))]; sr(m, 0, 0, 5.0, -2, 26)


@K("town/rime/gate", 4000)
def _(m, i): m.arch(9, 12, 5, 6.4, 9, RM, foot=2, point=.6, trim=RI, seg=12); [(m.on(s * 6, 0, 0), m.lathe(0, 0, 0, [(3.0, -2, "94b0d4"), (2.6, 1, RM), (2.2, 11, RM), (2.8, 12, RI), (2.7, 12.8, RI)], sides=8), m.lathe(0, 12.8, 0, [(2.5, 0, RI), (.9, 2.5, "c8e4fa"), (.02, 6, ("e8fcff", .45))], 6, smooth=False), m.on(), sr(m, s * 5.8, 0, 2.7, -2, 14)) for s in (-1, 1)]; [m.lathe(-3.6 + k * 1.2, 12, 0, [(.7, 0, RI), (.02, 3 + 1.4 * (k % 2), ("d8f6ff", .4))], 5, smooth=False) for k in range(7)]; icicles(m, -3.2, 3.2, 9.4, 2.5, 9, 5); [m.box(-2.6 + k * .87, 6.4, 0, .16, 2.6, .16, "5a7aa8", bev=.02) for k in range(7)]


@K("town/rime/keep", 6000)
def _(m, i):
    m.box(0, -2, 0, 27, 3, 21, "94b0d4", bev=.2); m.box(0, 1, 0, 22, 13, 15, RM, taper=.7, bev=.5); m.box(0, 13.6, 0, 21.4, .8, 14.4, RI, bev=.15); m.box(0, 14, -1, 13, 8, 10, RM, taper=.6, bev=.4); m.lathe(0, 21.6, -1, [(6, 0, RI), (3, 4, "c8e4fa"), (.02, 13, ("e8fcff", .5))], 8, smooth=False)
    for x, z, h, r in ((-11, 7, 18, 2.2), (11, 7, 18, 2.2), (-11, -7, 21, 2.3), (11, -7, 21, 2.3), (-5.4, 4.8, 23, 1.5), (5.4, 4.8, 23, 1.5)): m.on(x, 0, z); m.lathe(0, 0, 0, [(r * 1.4, -2, "94b0d4"), (r * 1.1, 2, RM), (r * .85, h * .9, RM), (r * 1.15, h, RI)], sides=8); m.lathe(0, h, 0, [(r * 1.1, 0, RI), (r * .4, h * .18, "c8e4fa"), (.02, h * .42, ("e8fcff", .5))], 6, smooth=False); m.window(0, h * .7, r * .88, .7, 2.2, RI, ("5fc8ff", .95), bars=False); m.on(); sr(m, x, z, r * 1.2, -2, h)
    m.door(0, 1, 7.5, 4, 7.4, "5a84b8", RI, steps=4, stone="c8dcf0", point=.5); [m.window(x, 3.5, 7.35, 1.4, 6.0, RI, ("7fd8ff", .9)) for x in (-7.4, -4.6, 4.6, 7.4)]; icicles(m, -10, 10, 13.6, 7.4, 24, 7); m.window(0, 15.5, 4.0, 2.4, 5, RI, ("a8e8ff", .95)); sb(m, 0, 0, 13.5, 10.5, -2, 1); sb(m, 0, 0, 11.2, 7.7, 0, 22); ss(m, 0, 11.3, 3.2, 1.2, -.1, 1)


@K("town/rime/throne", 1800)
def _(m, i): m.lathe(0, 0, 0, [(5.2, -.6, "a0bcdc"), (5.2, .3, RI), (4.2, .32, RI), (4.2, .65, RI)], 12, smooth=False); [m.crystal(math.sin(math.radians(a)) * 2.4, .4, -1.3 - abs(math.cos(math.radians(a))) * .3, .55, 8.4 * (1 - abs(a) / 150), ["6fd0ff", "f5a0e0", "a8ecff"][k % 3], "ffffff", .45, (math.sin(math.radians(a)) * .55, -.08), sides=5) for k, a in enumerate(range(-80, 81, 20))]; m.box(0, .6, -.2, 1.7, 1.1, 1.5, RI, bev=.15); m.box(0, 1.6, -.9, 1.7, 3.2, .4, "d8ecfc", taper=.25, bev=.1); [m.box(s * .95, .6, -.2, .3, 1.8, 1.5, "c0dcf4", bev=.08) for s in (-1, 1)]; m.solids += [["r", 0, 0, 5.2, -.6, .3], ["r", 0, 0, 4.2, -.6, .65]]; sb(m, 0, -1.2, 2.6, 1.0, 0, 7)


@K("town/rime/arch", 1500)
def _(m, i): m.arch(8, 8.2, 1.8, 5, 7, RM, foot=1.5, point=.7, trim=RI, seg=12); [m.lathe(-3.4 + k * 1.7, 8.2, 0, [(.6, 0, RI), (.02, 2.0 + 1.2 * (k == 2) + .5 * (k % 2), ("d8f6ff", .45))], 5, smooth=False) for k in range(5)]; icicles(m, -2, 2, 7.6, .9, 6, 3); [sb(m, s * 3.25, 0, .75, .95, -1.5, 8) for s in (-1, 1)]


@K(["town/rime/column"], 1200)
def _(m, i): m.lathe(0, 0, 0, [(1.1, -1, "94b0d4"), (1.1, .5, RI), (.7, .8, RM), (.6, 7.8, RM), (1.2, 8.6, RI), (1.2, 9, RI)], sides=8); m.crystal(.7, 0, .5, .3, 2.0, "6fd0ff", "ffffff", .4, (.15, .1)); sr(m, 0, 0, .9, -1, 9)


@K("town/rime/statue", 1200)
def _(m, i): m.box(0, -1, 0, 2.4, 1.8, 2.4, "94b0d4", bev=.1); m.on(0, .8, 0); figure(m, 4.6, "c8dff4", arm="in"); m.box(0, .1, .85, .3, 3.2, .1, RI, bev=.03); m.box(0, 2.5, .85, 1.1, .16, .2, RI, bev=.03); m.on(); icicles(m, -1, 1, .8, 1.2, 6, 1); sb(m, 0, 0, 1.2, 1.2, -1, 6)


# ---------------------------------------------------------------- Gull's Rest and Blackwake
GU = dict(wall="454c5e", wall2="f2ece4", roof="5c7088", trim="ffffff", stone="a8a4b0", door="d0402e", glass=("ffd98a", .6))


@K("town/gullsrest/lighthouse", 6000)
def _(m, i):
    H = 27; m.lathe(0, 0, 0, [(6.2, -4, "908c9c"), (6.0, .8, "a8a4b0"), (5.0, .9, "a8a4b0"), (4.8, 1.0, "fbf6f0")], 20)
    prof = []; n = 12
    for k in range(n): y = 1 + (H - 1) * k / n; y1 = 1 + (H - 1) * (k + 1) / n; r = lambda q: 4.7 - 1.9 * (q / H) ** .8; c = "fdf8f2" if k % 2 == 0 else "d8442f"; prof += [(r(y), y, c), (r(y1), y1 - .001, c)]
    m.lathe(0, 0, 0, prof, 22); m.lathe(0, H, 0, [(2.9, -.5, "3a3f4c"), (3.9, 0, "3a3f4c"), (3.9, .25, "5a6072"), (1.9, .25, "5a6072")], 20, cap=False); [m.box(math.sin(a) * 3.75, H + .25, math.cos(a) * 3.75, .08, 1.0, .08, "3a3f4c", bev=.01) for a in np.linspace(0, 6.283, 17)[:-1]]; m.lathe(0, H + 1.2, 0, [(3.72, 0, "3a3f4c"), (3.8, .04, "3a3f4c"), (3.72, .08, "3a3f4c")], 20, cap=False)
    [m.box(math.sin(a) * 1.9, H + .2, math.cos(a) * 1.9, .12, 3.0, .12, "3a3f4c", bev=.01) for a in np.linspace(0, 6.283, 9)[:-1]]; m.lathe(0, H + 3.1, 0, [(2.2, 0, "3a3f4c"), (2.3, .15, "d8442f"), (1.3, 1.2, "d8442f"), (.3, 1.9, "d8442f"), (.05, 2.6, GOLD)], 16); m.door(0, .9, 4.78, 1.5, 2.8, "d8442f", "a8a4b0", steps=2, stone="a8a4b0"); [m.window(math.sin(math.radians(a)) * (4.65 - y * .066), y, math.cos(math.radians(a)) * (4.65 - y * .066), .9, 1.5, "3a3f4c", ("ffd98a", .7), yaw=a) for a, y in ((0, 6), (80, 10), (170, 14), (250, 9), (330, 18), (60, 21))]
    m.solids += [["r", 0, 0, 6.0, -4, .8], ["r", 0, 0, 4.8, 0, 28]]; ss(m, 0, 6.6, 1.2, .8, 0, .85)


@K("town/gullsrest/lighthouse_light", 6000)
def _(m, i): m.lathe(0, -.9, 0, [(.5, 0, GOLD), (.9, .3, ("fff0b8", .98)), (1.1, .9, ("fffbe8", .99)), (.9, 1.5, ("fff0b8", .98)), (.4, 1.8, GOLD)], 12)


@K(["town/gullsrest/house_a", "town/gullsrest/house_b", "town/gullsrest/house_c"], 1200)
def _(m, i):
    k = V(i); st = dict(GU, wall=["454c5e", "f2ece4", "a83c30"][k], wall2=["f2ece4", "8fa8bc", "f2ece4"][k], door=["d0402e", "3f78a8", "3a5a70"][k]); house(m, [7, 6, 7.4][k], [6, 6.6, 6][k], [7.2, 8.4, 6.8][k], st, doorx=[-1.4, 0, 1.6][k], floors=[1, 2, 1][k], along=["z", "z", "x"][k], seed=31 + k, roofh=[3.8, 3.4, 3.4][k], swoop=.15); [m.ball(x, 1.5 + .3 * q, [3.15, 3.45, 3.15][k], .15, (["5fd0c8", "f0a050", "8ad06a"][q % 3], .3), 7) for q, x in enumerate((2.6, 2.9, 2.75))]


@K("town/gullsrest/inn", 1800)
def _(m, i): house(m, 12, 8, 9.2, dict(GU, wall="f6efe6", wall2="454c5e", roof="4f6a88"), floors=2, along="x", balcony=True, seed=35, roofh=4, swoop=.2, jetty=.2); m.on(5.2, 2.2, 2.6, 0); m.tube([(0, 0, 0), (0, .4, 2.4), (0, 1.0, 4.4)], .3, "8a5a3a", 7, .12); m.prism([(-1.3, 0), (1.3, 0), (1.6, 2.8), (-1.6, 2.8)], -1, 2.2, "8a5a3a"); [m.window(x, .7, 2.2, .7, 1.2, GOLD, GU["glass"]) for x in (-.7, .7)]; m.on(); [lantern(m, s * 1.6, 3.3, 4.6, ("ffd98a", .95), 1.2) for s in (-1, 1)]


@K("town/gullsrest/boathouse", 1200)
def _(m, i): posts(m, (-4.8, -1.6, 1.6, 4.8), (3.2,), 4.2, "5a4a48", .2); m.box(0, -1, -3.3, 10, 5.2, .4, "454c5e"); [m.box(s * 4.8, -1, 0, .4, 5.2, 6.8, "454c5e") for s in (-1, 1)]; m.gable(7, 10, 3, GU["roof"], y=4.1, over=.6, rows=6, gable="f2ece4", ridge="ffffff", yaw=90); m.on(0, .8, 0, 90); boat(m, 6, 2.0, 1.0, "d8a868", "fff6e6"); m.on(); [m.box(x, 0, 0, .3, .8, 2, WOOD) for x in (-1.8, 1.8)]; sb(m, 0, -3.3, 5, .3, -1, 6); [sb(m, s * 4.8, 0, .3, 3.4, -1, 6) for s in (-1, 1)]; sb(m, 0, 0, 3, 1.0, 0, 1.6)


@K("town/gullsrest/quay", 1200)
def _(m, i): m.box(0, -5.5, 0, 8.05, 8.0, 4, "a8a4b0", bev=.1); m.box(0, 2.3, 0, 8.05, .22, 4.1, "c4c0c8", bev=.05); [m.box(-3 + 2 * k, -1.5 + 1.2 * (k % 2), 2.02, 1.4, .6, .1, "bcb8c4", bev=.03) for k in range(4)]; m.lathe(3, 2.5, 1.4, [(.22, 0, "3a3f4c"), (.18, .4, "3a3f4c"), (.3, .5, "3a3f4c"), (.28, .65, "3a3f4c")], 9); sb(m, 0, 0, 4.02, 2, -5.5, 2.5)


# Out of the water: steps down along a quay, the top at y 0 (its landing towards -z), the foot towards +z. The foot is a shelf one metre under the water: a swimmer's feet hang at -1.18 m and he steps up .35;
# he must stand there before the next step touches him, or it stops him (tests/swim.gd). Beside it two painted posts with lamps, seen from the water.
WATER_STAIRS = {"town/gullsrest/sea_stair": (2.6, 7.0, 3.6, "aca6c0", "c6bcd6", "d8513f", "f6efe2", "ffc868"), "town/gullsrest/jetty_stair": (2.2, 7.0, 3.6, "5a5560", "a89a90", "d8513f", "f6efe2", "ffc868")}      # wide, long, so far the water lies under its top, stone, edge, post, post, lamp
SHELF = 1.4


@K(list(WATER_STAIRS), 500)
def _(m, i):
    w, run, sea, c, trim, p, q, lamp = WATER_STAIRS[i]; deep = sea + 1.; n = int(round(deep / .3)); h = deep / n; d = run / n; wood = "jetty" in i; Z = run + SHELF
    if not wood: m.box(0, -deep - 3, -.9, w, deep + 2.9, 1.8, c, bev=.06); m.box(0, -deep - 3, run + SHELF / 2, w, 3, SHELF, c, bev=.05)
    else: m.box(0, -deep - .12, run + SHELF / 2, w, .12, SHELF, trim, bev=.02)
    m.box(0, -.14, -.9, w + .1, .14, 1.9, trim, bev=.04)
    for k in range(n):
        y = -h * (k + 1); z = d * (k + .5)
        if wood: m.box(0, y - .1, z, w, .1, d * 1.02, shade(trim, .08 * math.sin(k * 2.3)), bev=.015)
        else: m.box(0, -deep - 3, z, w, deep + 3 + y, d * 1.03, shade(c, .04 * (k % 2)), bev=.03); m.box(0, y - .02, z + d * .36, w + .04, .05, .12, trim, bev=.015)
    if wood:
        for s in (-1, 1):
            t = m.T.copy(); m.T = t @ M().on(s * w / 2, -deep / 2 - .1, run / 2, 0, 1, math.degrees(math.atan2(deep, run))).T; m.box(0, -.14, 0, .12, .28, math.hypot(run, deep), c, bev=.02); m.T = t
            for z in (-1.6, .3, 2.2, 4.1): m.lathe(s * (w / 2 - .12), -deep - 3, z, [(.14, 0, c), (.11, deep + 2.9 - deep * max(0, z) / run, c)], 7)
            for k in range(1, int(deep)): m.box(s * (w / 2 - .1), -k - .3, run * k / deep / 2 - .9, .07, .2, run * k / deep + 1.7, shade(c, .06 * (k % 2)), bev=.01)      # boarded up under the steps
    x = w / 2 - .13; z = Z - .13
    for s in (-1, 1):      # painted in rings, as the marks of a harbour, on the outer corners of the shelf: beside the steps they made a pocket in which he stuck
        for k in range(8): y = -sea - 1.6 + k * .5; m.lathe(s * x, y, z, [(.13, 0, [p, q][k % 2]), (.13, .5, [p, q][k % 2])], 9)
        y = -sea + 2.4; m.lathe(s * x, y, z, [(.2, 0, trim), (.2, .1, trim), (.17, .16, (lamp, .95)), (.2, .34, (lamp, .95)), (.15, .52, (lamp, .95)), (.22, .56, p), (.03, .8, p)], 9)
    m.light(0, -sea + 2.6, z, "lamp", lamp, 10, 1.)
    sb(m, 0, -.9, w / 2, .95, -deep - 3, 0); ss(m, 0, run / 2, w / 2, run / 2, -deep, 0); sb(m, 0, run + SHELF / 2 - .1, w / 2, SHELF / 2 + .1, -deep - 1, -deep)
    [sr(m, s * x, z, .13, -deep, -sea + 2.9) for s in (-1, 1)]


@K("town/gullsrest/bollard", 200)
def _(m, i): m.lathe(0, 0, 0, [(.24, -.3, "3a3f4c"), (.2, .45, "4a5060"), (.33, .55, "4a5060"), (.3, .75, "4a5060")], 9); sr(m, 0, 0, .28, 0, .7)


@K("town/gullsrest/wall", 700)
def _(m, i): m.box(0, -1, 0, 8.05, 2.0, .7, "a8a4b0", bev=.08); m.box(0, .95, 0, 8.05, .2, .9, "c4c0c8", bev=.06); [m.box(-3.4 + k * 1.15, .1 + .4 * (k % 2), .36, .8, .34, .08, ["bcb8c4", "9894a4"][k % 2], bev=.03) for k in range(7)]; sb(m, 0, 0, 4.02, .42, -1, 1.15)


def ship(m, L, w, H, c, trim, sail, masts=3, torn=False, furled=False, deck_y=3.4, light="ffd98a"):
    n = 18; S = np.linspace(-1, 1, n + 1); V_ = []; C = []; prof = ((-1, 1.0), (-.98, .7), (-.86, .4), (-.5, .12), (0, 0), (.5, .12), (.86, .4), (.98, .7), (1, 1.0)); nn = len(prof)
    for s in S:
        b = w / 2 * (1 - max(0, s) ** 2.6) * (1 - .25 * max(0, -s) ** 3) + .05; top = deck_y + .9 + (1.2 * max(0, s) ** 3 + 2.4 * max(0, -s - .35))
        for k, (x, y) in enumerate(prof): V_.append((x * b, -2.4 + (top + 2.4) * y, s * L / 2)); C.append(lin(trim if k in (1, 7) else shade(c, -.15 + .06 * abs(k - 4))))
    I = [q for i in range(n) for k in range(nn - 1) for q in ((i * nn + k, i * nn + k + 1, (i + 1) * nn + k), (i * nn + k + 1, (i + 1) * nn + k + 1, (i + 1) * nn + k))]; m.raw(V_, I, np.array(C), True); m.raw(V_, np.array(I)[:, ::-1], np.array(C) * [.7, .7, .75, 1], True)
    m.raw([V_[k] for k in range(nn)], [(0, k + 1, k) for k in range(1, nn - 1)], c); [m.tube([V_[i * nn + q] for i in range(n + 1)], .13, trim, 5) for q in (0, nn - 1)]
    P = [(V_[i * nn][0] * .97, V_[i * nn][2]) for i in range(n + 1)] + [(V_[i * nn + nn - 1][0] * .97, V_[i * nn + nn - 1][2]) for i in range(n, -1, -1)]; m.slab(P, deck_y - .2, deck_y, "c8a070" if not torn else "7a8078")
    z0 = -L * .36; m.box(0, deck_y, z0, w * .74, 2.6, L * .2, c, bev=.1); m.box(0, deck_y + 2.6, z0, w * .8, .2, L * .22, "c8a070" if not torn else "7a8078"); [m.window(x, deck_y + .7, z0 - L * .1, .9, 1.2, trim, (light, .85), yaw=180) for x in np.linspace(-w * .24, w * .24, 3)]; [lantern(m, s * w * .32, deck_y + 4.2, z0 - L * .1, (light, .95), 1.8, trim) for s in (-1, 1)]
    for k, z in enumerate(np.linspace(-L * .2, L * .27, masts)):
        h = H * [.8, 1.0, .78][k % 3]; hh = h * (.62 if torn and k != 1 else 1); m.lathe(0, deck_y, z, [(.38, 0, "8a5a3a" if not torn else "4a4a50"), (.22, hh - deck_y, "8a5a3a" if not torn else "4a4a50")], 8)
        for j, y in enumerate((.42, .68, .88)):
            if y * h > hh: continue
            ww = w * [1.15, .9, .6][j]; m.tube([(-ww / 2, y * h, z), (ww / 2, y * h, z)], .11, "6a4430" if not torn else "4a4a50", 6)
            if furled: m.tube([(-ww * .45, y * h - .25, z), (0, y * h - .38, z), (ww * .45, y * h - .25, z)], .24, sail, 7)
            elif j < 2: hgt = h * .21; g = np.random.default_rng(k * 3 + j); r = [g.random() for _ in range(9)]; m.cloth(lambda u, v, ww=ww, y=y, z=z, hgt=hgt, r=r: ((u - .5) * ww * .94, y * h - .1 - v * hgt * (1 - (.6 * r[int(u * 8)] if torn else 0) * (v > .5)), z + .9 * math.sin(math.pi * v) * .9), 8, 5, sail)
        m.cloth(lambda u, v, z=z, hh=hh: (v * 1.8, hh - u * .7 * (1 - v * .6), z), 2, 5, trim if not torn else "3a4a48")
    m.tube([(0, deck_y + 1.4, L * .47), (0, deck_y + 4.0, L * .62)], .2, trim, 6, .08)


@K("town/gullsrest/ship", 3000)
def _(m, i): ship(m, 18, 5.4, 15, "2f5a9a", GOLD, "fff6e6", 3, furled=True, deck_y=2.2); sb(m, 0, 0, 2.5, 7.4, -2, 2.2); [sb(m, s * 2.5, -1, .2, 6.5, -2, 3.2) for s in (-1, 1)]; sb(m, 0, -6.5, 2.0, 1.9, 0, 5)


@K("town/blackwake/ship", 3000)
def _(m, i): ship(m, 26, 7.6, 22, "4a3a40", "b8503a", "3a3448", 3, deck_y=3.4, light="ff9a4a"); sb(m, 0, 0, 3.6, 11, -2, 3.4); [sb(m, s * 3.6, -1, .2, 9.5, -2, 4.5) for s in (-1, 1)]; sb(m, 0, -9.4, 2.9, 2.7, 0, 6.2)


@K("town/blackwake/galleon", 6000)
def _(m, i):
    ship(m, 40, 13, 26, "3f4a4c", "5f8a80", "2f3a40", 3, torn=True, deck_y=5.0, light="7fffb0"); m.slab([(-5.6, -12), (5.6, -12), (5.6, 12), (-5.6, 12)], 4.7, 5.02, "7f8a80"); sb(m, 0, 0, 6.0, 12.5, -3, 5.0); [sb(m, s * 6.2, 0, .25, 13, 0, 6.1) for s in (-1, 1)]; sb(m, 0, -14.4, 5, 4, 0, 8.0); m.solids += [["r", 0, z, .45, 5, 14] for z in ()]
    t = m.T.copy(); m.T = t @ M().on(0, 2.4, 16.8, 0, 1, 27).T; [m.box(0, 0, -5.6 + k * .62, 2.6, .12, .56, "7f8a80", bev=.02) for k in range(18)]; m.T = t; ss(m, 0, 16.8, 1.4, 5.2, 0, 5.0); g = np.random.default_rng(2); [m.ball((-1) ** k * (5.9 + g.random() * .4), 1 + g.random() * 3.5, (g.random() - .5) * 26, .3 + g.random() * .3, ["7a9a8a", "a8b8a0", "5a7a78"][k % 3], 6, .7) for k in range(30)]


@K(["town/blackwake/shack_a", "town/blackwake/shack_b"], 900)
def _(m, i): k = V(i); m.on(0, 0, 0, 0, 1, 0, [2, -3][k]); m.box(0, -.8, 0, 5.4, 3.6, 4.4, ["8a6a5a", "7a7068"][k], taper=-.1); [m.box(-2.4 + q * .8, 0, 2.28, .7, 2.6 + .2 * (q % 2), .1, shade(["a07a62", "8f857a"][k], .1 * math.sin(q * 2)), bev=.02) for q in range(7) if abs(-2.4 + q * .8) > .7]; m.cloth(lambda u, v: ((u - .5) * 6.6, 3.0 + 1.9 * (1 - abs(2 * v - 1)) - .2 * math.sin(u * math.pi), (v - .5) * 5.8), 6, 8, ["d8c8a8", "a84a4a"][k], ["c84a3a", "f0e0c0"][k], 6, part=None); m.door(0, 0, 2.3, 1.2, 2.1, "5a4038", "4a3a3a", point=0); m.on(); lantern(m, 1.2, 2.6, 2.7, ("ff9a4a", .95)); sb(m, 0, 0, 2.8, 2.3, -.8, 4)


@K("town/blackwake/mast", 1500)
def _(m, i): m.on(0, 0, 0, 0, 1, 0, 9); m.lathe(0, -1, 0, [(.42, 0, "6a4a40"), (.22, 14.5, "7a5a4a")], 8); m.tube([(-3.4, 9.5, 0), (3.2, 8.8, 0)], .14, "6a4a40", 6); m.lathe(0, 11.5, 0, [(.9, 0, "7a5a4a"), (1.1, .9, "8a6a5a"), (.95, .85, "5a4038")], 10); m.cloth(lambda u, v: ((u - .5) * 5.6, 9.1 - v * (3.6 - 1.6 * math.sin(u * 9) ** 2), .5 * math.sin(v * 3)), 10, 5, "c8bca8"); m.on(); sr(m, 0, 0, .5, -1, 10)


@K("town/blackwake/cannon", 300)
def _(m, i): m.box(0, .3, -.1, .8, .35, 1.4, "8a4a38", bev=.04); [wheel(m, s * .5, .25, z, .25, "6a4a40") for s in (-1, 1) for z in (-.5, .4)]; m.on(0, .85, -.7, 0, 1, 84); m.lathe(0, 0, 0, [(.28, 0, "4a5060"), (.3, .1, "4a5060"), (.24, .5, "5a6072"), (.19, 1.8, "5a6072"), (.25, 1.9, "4a5060"), (.25, 2.0, "4a5060"), (.14, 1.98, "20242e")], 10); m.on(); sb(m, 0, 0, .55, 1.0, 0, 1)


@K("town/blackwake/keg", 200)
def _(m, i): m.lathe(0, 0, 0, [(.24, 0, "8a5434"), (.31, .35, "a86a40"), (.24, .7, "8a5434")], 10); [m.lathe(0, y, 0, [(.29, 0, IRON), (.31, .03, IRON), (.29, .06, IRON)], 10, cap=False) for y in (.12, .5)]; m.box(0, .3, .3, .26, .2, .03, "f0e0c0", bev=.01); sr(m, 0, 0, .3, 0, .7)


@K("town/blackwake/tent", 700)
def _(m, i): m.tent(4, 4.4, 2.8, "d8c8a8", "b84a3a", 8); sb(m, 0, 0, 1.75, 2.1, 0, 2.3)


@K("town/blackwake/flag", 700)
def _(m, i): m.lathe(0, 0, 0, [(.13, -.6, "5a4038"), (.07, 6, "6a4a40")], 7); m.cloth(lambda u, v: (.06 + v * 2.6, 5.9 - u * 1.6, .12 * math.sin(v * 6)), 4, 8, "2f2a3a"); k = m.part; m.part = "cloth"; m.raw([(1.3, 5.5, .2), (.95, 5.2, .2), (1.3, 4.8, .2), (1.65, 5.2, .2)], [(0, 1, 2), (0, 2, 3)], "f0e8dc", uv=[(.5, 0)] * 4); m.part = k; sr(m, 0, 0, .15, 0, 6)


@K("town/blackwake/plank_bridge", 500)
def _(m, i): deck(m, 8, 2.0, .35, "9a8070", "rope", thick=.12)


# ---------------------------------------------------------------- Last Light
LL = dict(cloth="eceaf4", mid="2f3a78", silver="b9c4d8", glow=("7ff0f0", .95))


@K(["town/lastlight/tent_a", "town/lastlight/tent_b"], 700)
def _(m, i): k = V(i); m.tent(4.6, 5, 3.4, LL["cloth"] if k == 0 else "c8cce4", LL["mid"], 8 if k == 0 else 6); m.lathe(0, 0, 2.5, [(.08, -.3, "6a7088"), (.07, 3.5, "6a7088"), (.12, 3.55, LL["silver"]), (.01, 4.0, LL["silver"])], 6); m.box(.8, .1, -.6, .9, .3, 2.0, "6a7088"); m.box(.8, .38, -.6, .84, .14, 1.6, LL["mid"], bev=.05); [sb(m, s * 1.8, 0, .45, 2.4, 0, 2.4) for s in (-1, 1)]; sb(m, 0, -2.4, 2, .15, 0, 3); m.crystal(0, 2.4, 1.4, .1, .5, "4fd8e0", "ffffff", .95)


@K("town/lastlight/command_tent", 1200)
def _(m, i):
    n = 14
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; mid = (a0 + a1) / 2; c = LL["mid"] if k % 2 else "3f4c98"; P = [[(math.sin(a) * r, y, math.cos(a) * r) for a in (a0, a1)] for r, y in ((4.5, 2.4), (2.7, 3.4), (1.1, 4.8), (.05, 6.0))]; [m.raw(P[j] + P[j + 1], [(0, 1, 2), (1, 3, 2), (0, 2, 1), (1, 2, 3)], shade(c, .05 * j)) for j in range(3)]
        if .55 < mid < 5.74: m.raw([(math.sin(a) * 4.0, y, math.cos(a) * 4.0) for a in (a0, a1) for y in (0, 2.55)], [(0, 2, 1), (1, 2, 3), (0, 1, 2), (1, 3, 2)], LL["cloth"]); sb(m, math.sin(mid) * 4, math.cos(mid) * 4, .95, .15, 0, 3, math.degrees(mid))
        m.raw([(math.sin(a) * 4.5, 2.4, math.cos(a) * 4.5) for a in (a0, a1)] + [(math.sin(mid) * 4.55, 1.95, math.cos(mid) * 4.55)], [(0, 2, 1), (0, 1, 2)], LL["silver"]); m.ball(math.sin(mid) * 3.0, 3.35, math.cos(mid) * 3.0, .09, ("e8f8ff", .8), 5)
    m.lathe(0, 0, 0, [(.12, 0, "6a7088"), (.1, 6.3, "6a7088")], 8); m.crystal(0, 6.2, 0, .22, 1.2, "4fd8e0", "e8fff8", .95); m.box(0, .75, .2, 2.2, .1, 1.4, "8a7a80"); m.box(0, .85, .2, 1.8, .02, 1.1, "f4e8c8", bev=.004); posts(m, (-.9, .9), (-.3, .7), .75, "6a5a60", .06); sb(m, 0, .2, 1.1, .7, 0, .9)


@K("town/lastlight/shard", 3000)
def _(m, i):
    m.lathe(0, 0, 0, [(2.4, -.6, "5a608a"), (2.4, .12, "8a90b8"), (1.9, .14, "8a90b8"), (1.9, .3, "a0a8cc")], 12, smooth=False); m.crystal(0, .1, 0, .75, 4.2, "28b8d0", "c8a0ff", .92, (.10, 0)); [m.crystal(math.sin(a) * 1.0, .15, math.cos(a) * 1.0, .28, h, c, "f0e0ff", .9, (math.sin(a) * .22, math.cos(a) * .22)) for a, h, c in ((.4, 1.9, "8a6af0"), (1.9, 1.4, "28c8d0"), (3.2, 2.2, "28b8d0"), (4.6, 1.2, "b07af8"), (5.5, 1.7, "38d8d8"))]; [m.crystal(math.sin(a) * 1.7, y, math.cos(a) * 1.7, .12, .55, "8ff0f0", "ffffff", .95) for a, y in ((1.0, 2.2), (2.7, 3.1), (4.2, 2.6), (5.8, 3.4))]; m.solids += [["r", 0, 0, 2.4, -.6, .12], ["r", 0, 0, 1.4, 0, 4]]


@K("town/lastlight/barricade", 700)
def _(m, i): [m.tube([(x, -.3, -.6), (x + .15, 2.1, .7)], .11, "7a6a70", 6, .03) for x in np.linspace(-1.7, 1.7, 6)]; [m.tube([(x + .3, -.3, .7), (x + .2, 1.6, -.5)], .1, "8a7a80", 6, .05) for x in np.linspace(-1.7, 1.4, 5)]; m.tube([(-2, 1.0, .05), (2, 1.05, .05)], .11, "6a5a60", 6); [m.ball(-1.5 + k * .6, .2 + .28 * (k % 2), -.5, .34, "c8c0b0", 7, .6, sx=1.3) for k in range(6)]; sb(m, 0, 0, 2, .6, 0, 2)


# ---------------------------------------------------------------- Evernight
EV = dict(wall="3f3f6e", wall2="4a4a80", hi="8a88c8", gold=("ffc85a", .92), vio=("a85af8", .9), stone="33335a")


def blade(m, x, y, z, r, h, c="5a58a0"): m.lathe(x, y, z, [(r, 0, c), (r * .55, h * .4, shade(c, .1)), (.02, h, shade(c, .35))], 4, smooth=False)


@K("town/evernight/castle_wall", 5000)
def _(m, i): m.box(0, -2.5, 0, 14.05, 13.6, 2.8, EV["wall"], bev=.1); m.box(0, 11.0, 0, 14.05, .6, 3.4, EV["wall2"], bev=.1); [blade(m, -6 + 2 * k, 11.5, 1.3, .7, 2.0 + .6 * (k % 2)) for k in range(7)]; [m.box(x, -2.5, 1.45, 1.3, 13.4, .9, EV["stone"], taper=.15, bev=.1) for x in (-7, -2.33, 2.33)]; [m.window(x, 4, 1.4, 1.1, 4.2, EV["hi"], EV["gold"] if k else EV["vio"], bars=True) for k, x in enumerate((-4.7, 0, 4.7))]; sb(m, 0, 0, 7.02, 1.7, -2.5, 11.6)


@K("town/evernight/castle_tower", 7000)
def _(m, i): m.lathe(0, 0, 0, [(7, -3, EV["stone"]), (6.4, 1, EV["wall"]), (4.9, 7, EV["wall"]), (4.3, 21, EV["wall2"]), (5.6, 23, EV["hi"]), (5.7, 24.4, EV["wall2"]), (4.4, 24.5, EV["wall2"]), (4.1, 27, EV["wall2"])], sides=10); m.lathe(0, 27, 0, [(4.9, -.4, EV["hi"]), (3.4, 2, "4a4a98"), (1.4, 5.6, "5a58b0"), (.03, 10.5, "a8a4e8")], sides=10); [blade(m, math.sin(a) * 5.4, 24.2, math.cos(a) * 5.4, .8, 4.6) for a in np.linspace(0, 6.283, 9)[:-1]]; [m.window(math.sin(math.radians(a)) * (5.3 - y * .04), y, math.cos(math.radians(a)) * (5.3 - y * .04), 1.0, 2.8, EV["hi"], EV["gold"], yaw=a) for a, y in ((18, 6), (90, 10), (162, 14), (234, 8), (306, 16), (54, 18), (198, 19))]; sr(m, 0, 0, 5.9, -3, 32)


@K("town/evernight/castle_gate", 6000)
def _(m, i): m.arch(11, 17, 7, 7.4, 12, EV["wall"], foot=2.5, point=.7, trim=EV["hi"], seg=14); [(m.on(s * 7.6, 0, 0), m.lathe(0, 0, 0, [(3.9, -3, EV["stone"]), (3.4, 1, EV["wall"]), (2.8, 15, EV["wall2"]), (3.6, 16.4, EV["hi"]), (3.6, 17.4, EV["wall2"])], sides=8), m.lathe(0, 17.4, 0, [(3.3, 0, "4a4a98"), (1.2, 3.4, "5a58b0"), (.03, 7.4, "a8a4e8")], sides=8), [m.window(math.sin(math.radians(a)) * 3.05, y, math.cos(math.radians(a)) * 3.05, .9, 2.6, EV["hi"], EV["gold"], yaw=a) for a, y in ((0, 5), (0, 11), (67, 8))], m.on(), sr(m, s * 7.4, 0, 3.5, -3, 20)) for s in (-1, 1)]; [blade(m, -4.5 + 1.8 * k, 17, 0, 1.0, 3 + 2.4 * (k in (2, 3))) for k in range(6)]; m.on(0, 14.4, 3.55, 0, 1, 90); m.lathe(0, 0, 0, [(1.4, 0, EV["hi"]), (1.2, .2, EV["vio"])], 16); m.on()


@K("town/evernight/castle_keep", 9000)
def _(m, i):
    w = EV["wall"]; m.box(0, -3, 0, 41, 4, 35, EV["stone"], bev=.3); m.box(0, 1, 0, 32, 17, 25, w, taper=.8, bev=.6); m.box(0, 17.4, 0, 31, 1.2, 24, EV["hi"], bev=.2); m.gable(24, 30, 11, "45459a", y=18.4, over=1, swoop=.4, rows=9, gable=EV["wall2"], ridge=EV["hi"], yaw=90); m.box(0, 1, 12.5, 13, 25, 6, EV["wall2"], taper=.5, bev=.4); m.gable(13, 7, 11, "45459a", y=25.6, over=.7, swoop=.5, rows=9, gable=EV["wall2"], ridge=EV["hi"], z=12.5)
    m.on(0, 20, 15.3, 0, 1, 90); m.lathe(0, 0, 0, [(3.9, 0, EV["hi"]), (3.8, .4, EV["hi"]), (3.3, .42, EV["hi"])], 26, cap=False); m.lathe(0, .15, 0, [(3.3, 0, ("c87aff", .95)), (3.3, .02, ("ffd88a", .95))], 26); m.on(); [(m.on(0, 20, 15.6, 0, 1, 0, a), m.box(0, -3.4, 0, .22, 6.8, .14, EV["hi"], bev=.02), m.on()) for a in range(0, 180, 30)]
    m.door(0, 1, 15.55, 5.4, 10, "26264a", EV["hi"], steps=5, stone=EV["wall2"], point=.6); [m.window(s * x, 4, 12.35, 1.9, 9, EV["hi"], EV["gold"]) for s in (-1, 1) for x in (9.6, 13.4)]; [m.window(s * 15.75, 4, z, 1.9, 9, EV["hi"], EV["gold"], yaw=90 * s) for s in (-1, 1) for z in (-8, -3, 2, 7)]
    for x, z, h, r, br in ((-8, 13.6, 32, 2.2, 0), (8, 13.6, 32, 2.2, 0), (-17, 11, 26, 3, 0), (17, 11, 26, 3, 0), (-17, -12, 30, 3.2, 0), (17, -12, 30, 3.2, 0), (0, -5, 40, 4.6, 1)):
        m.on(x, 0, z); m.lathe(0, 0, 0, [(r * 1.3, -3, EV["stone"]), (r, 3, w), (r * .86, h * .9, EV["wall2"]), (r * 1.18, h * .96, EV["hi"]), (r * 1.15, h, EV["wall2"])], sides=8)
        if br: [m.rock(math.sin(q) * 3.4, h + 1.4 + q * .4, math.cos(q) * 3.0, 2.2, 1.8, 2, w, seed=int(q * 9)) for q in (0, 1.4, 3, 4.4)]; m.lathe(0, h + 5, 0, [(1.0, -1.4, EV["stone"]), (r * .95, 0, w), (r * .84, 5, EV["wall2"]), (r * 1.1, 5.6, EV["hi"])], sides=8); m.lathe(0, h + 10.6, 0, [(r * 1.05, 0, "45459a"), (r * .4, 5, "5a58b0"), (.03, 10, "a8a4e8")], sides=8); m.ball(0, h + 1.6, 0, 1.4, ("b86aff", .97), 12)
        else: m.lathe(0, h, 0, [(r * 1.1, 0, "45459a"), (r * .45, h * .2, "5a58b0"), (.03, h * .42, "a8a4e8")], sides=8)
        [m.window(math.sin(q) * r * .9, h * .74, math.cos(q) * r * .9, .9, 2.8, EV["hi"], EV["gold"], yaw=math.degrees(q)) for q in (0, 1.57, 3.14, 4.71)]; m.on(); sr(m, x, z, r * 1.15, -3, h)
    sb(m, 0, 0, 20.5, 17.5, -3, 1); sb(m, 0, 0, 16.2, 12.7, 0, 30); sb(m, 0, 13, 6.6, 3, 0, 30); ss(m, 0, 18.4, 4.2, 1.4, -.1, 1)


@K("town/evernight/abbey", 4000)
def _(m, i):
    w, h2 = "54548c", "9a98d4"; m.box(0, -2, 0, 22, 2.2, 14, EV["stone"], bev=.15); m.arch(14, 17, 1.4, 4, 8, w, x=-10.4, yaw=90, foot=1, point=.6, trim=h2, seg=12); m.on(-11.2, 12, 0, 270, 1, 90); m.lathe(0, 0, 0, [(2.3, 0, h2), (1.9, .25, h2)], 20, cap=False); m.lathe(0, .05, 0, [(1.9, 0, EV["vio"]), (1.9, .02, EV["vio"])], 20); m.on()
    for s in (-1, 1):
        for k, x in enumerate((-7.4, -3.4, .6, 4.6, 8.6)): t = [13, 11.5, 8, 10, 6][(k + (s > 0) * 2) % 5]; m.box(x, 0, s * 6.4, 4.05, t, 1.1, shade(w, .04 * (k % 2)), bev=.08); (m.window(x, 2.2, s * 6.98, 1.6, min(6.5, t - 3.5), h2, EV["vio"], yaw=0 if s > 0 else 180), m.window(x, 2.2, s * 5.84, 1.6, min(6.5, t - 3.5), h2, EV["vio"], yaw=180 if s > 0 else 0)); m.box(x + 2, 0, s * 7.3, 1.0, t * .8, 1.4, EV["stone"], taper=.15, bev=.1); sb(m, x, s * 6.6, 2.05, 1.0, -2, t)
        [m.tube([(x, 11, s * 5.8), (x, 14.5, s * 3.8), (x, 16.4, s * 1.4)], .4, w, 7, .3) for x in (-7.4, -3.4)]
    m.box(10.6, 0, 0, 1.2, 9, 13.6, w, bev=.1); sb(m, 10.6, 0, .7, 6.8, -2, 9); [sb(m, -10.4, s * 4.6, .8, 2.5, -2, 14) for s in (-1, 1)]; [(m.lathe(x, .2, s * 3.4, [(.7, 0, EV["stone"]), (.45, .5, h2), (.42, q, h2)], 9), sr(m, x, s * 3.4, .5, 0, q)) for x, q in ((-6, 7), (-1, 4), (4, 6)) for s in (-1, 1)]; m.box(7.6, .2, 0, 2.6, 1.2, 1.4, h2, bev=.1); m.box(7.6, 1.4, 0, 2.0, .06, .9, EV["vio"]); sb(m, 7.6, 0, 1.3, .7, 0, 1.4); sb(m, 0, 0, 11, 7, -2, .2)


@K("town/evernight/observatory", 5000)
def _(m, i):
    w, h2 = "4a4a84", "a09ee0"; m.lathe(0, 0, 0, [(11.6, -2, EV["stone"]), (11.6, .15, EV["stone"])], 32); m.solids.append(["r", 0, 0, 11.6, -2, .15])
    for k in range(20):
        a = k * 18
        if a < 28 or a > 332: continue
        q = math.radians(a); m.box(math.sin(q) * 10.7, .1, math.cos(q) * 10.7, 3.5, 7.4, 1.0, shade(w, .05 * (k % 2)), yaw=a, bev=.08); sb(m, math.sin(q) * 10.7, math.cos(q) * 10.7, 1.75, .6, -1, 9, a); (m.window(math.sin(q) * 11.2, 2.2, math.cos(q) * 11.2, 1.3, 3.6, h2, EV["gold"], yaw=a), m.window(math.sin(q) * 10.2, 2.2, math.cos(q) * 10.2, 1.3, 3.6, h2, EV["gold"], yaw=a + 180)) if k % 2 else m.lathe(math.sin(q) * 11.2, 0, math.cos(q) * 11.2, [(.7, 0, EV["stone"]), (.45, .5, h2), (.4, 7, h2), (.7, 7.6, h2)], 8)
    m.lathe(0, 7.4, 0, [(10.4, 0, h2), (11.5, .2, h2), (11.5, .9, h2), (10.4, 1.0, h2)], 30, a0=26, a1=334, cap=False)
    R = lambda t: 11 * math.cos(t); T = np.linspace(0, 1.35, 7); prof = [(R(t), 11 * math.sin(t) * .75, shade("3f58b0", .1 * k / 6)) for k, t in enumerate(T)]; m.lathe(0, 8.4, 0, prof, 16, a0=60, a1=230, cap=False); m.lathe(0, 8.4, 0, [(r - .35, y, ("2a2a68", .1)) for r, y, c in prof][::-1], 16, a0=60, a1=230, cap=False); [m.tube([(math.sin(math.radians(a)) * R(t), 8.4 + 11 * math.sin(t) * .75, math.cos(math.radians(a)) * R(t)) for t in T], .22, h2, 6) for a in range(60, 231, 34)]; [m.ball(math.sin(a) * 8 * (1 - y / 9), 9.5 + y, math.cos(a) * 8 * (1 - y / 9), .1, ("ffffff", .98), 4) for a, y in [(1.1 + .19 * k, (k * 1.7) % 6) for k in range(15)]]


@K("town/evernight/throne_dais", 1500)
def _(m, i): [(m.lathe(0, 0, 0, [(r, -.8 if k == 0 else .3 * k, EV["stone"]), (r, .3 * (k + 1), ["4a4a80", "54548c", "6260a0"][k])], 40), m.solids.append(["r", 0, 0, r, -.8, .3 * (k + 1)])) for k, r in enumerate((12, 11, 10))]; [m.box(math.sin(math.radians(a)) * 7.6, .9, math.cos(math.radians(a)) * 7.6, .3, .02, 3.4, EV["vio"], yaw=a, bev=.004) for a in range(0, 360, 30)]; m.lathe(0, .9, 0, [(5.2, 0, ("b86aff", .8)), (5.2, .03, ("b86aff", .8)), (4.9, .03, "4a4a80")], 36, cap=False)


@K("town/evernight/throne", 2500)
def _(m, i): m.box(0, -.4, 0, 5, 1.2, 4, EV["stone"], bev=.12); m.box(0, .8, 0, 2.4, 1.3, 2.2, "2a2a50", bev=.12); m.box(0, 2.0, -1.0, 2.6, 5.4, .6, "2a2a50", taper=.35, bev=.12); [m.box(s * 1.35, .8, 0, .5, 2.2, 2.4, EV["wall2"], bev=.1) for s in (-1, 1)]; [m.lathe(math.sin(math.radians(a)) * 1.6, 3.2 + math.cos(math.radians(a)) * .6, -1.3, [(.42, 0, "3a3a68")], 4) if 0 else (m.on(math.sin(math.radians(a)) * 1.3, 3.6 + math.cos(math.radians(a)) * 1.0, -1.4, 0, 1, 0, -a), blade(m, 0, 0, 0, .5, 5.8 - abs(a) * .022, "4a4888"), m.on()) for a in range(-105, 106, 21)]; m.ball(0, 5.6, -.8, .55, ("c87aff", .97), 12); m.lathe(0, 0, 0, [], 3) if 0 else None; sb(m, 0, 0, 2.5, 2, -.4, .8); sb(m, 0, -.7, 1.7, 1.2, 0, 9)


@K("town/evernight/bridge", 2500)
def _(m, i): deck(m, 24, 6, 0, "54548c", "stone", along=16, thick=.6, boards=False, stone=EV["wall2"], rh=1.1); [m.rock(x, -3.6 - .4 * (k % 2), z, 5.4 - abs(z) * .14, 3.4, 4.6, EV["wall"], seed=k, top=EV["wall2"]) for k, (x, z) in enumerate(((0, -9), (.4, -4.5), (-.3, 0), (.3, 4.5), (0, 9)))]; [blade(m, s * 2.7, 1.0, z, .45, 2.4) for s in (-1, 1) for z in (-11.4, -4, 4, 11.4)]


@K("town/evernight/arch", 2000)
def _(m, i): m.arch(8, 9.6, 2, 5, 8, "54548c", foot=1.5, point=.8, trim="9a98d4", seg=12); blade(m, 0, 9.6, 0, .9, 3); [m.rock(x, y, 0, 1.2, 1.0, 1.0, "54548c", seed=k) for k, (x, y) in enumerate(((3.2, 10.6), (4.1, 11.8), (2.6, 12.6)))]; [sb(m, s * 3.25, 0, .75, 1.05, -1.5, 9) for s in (-1, 1)]


@K(["town/evernight/floating_ruin_a", "town/evernight/floating_ruin_b", "town/evernight/floating_ruin_c"], 6000)
def _(m, i):
    k = V(i); r = [4, 6, 8][k]; g = np.random.default_rng(k); seg = 12; V_ = []; C = []
    for t, q, c in ((0, 1, "6a5ab8"), (-.12, 1.04, "4a4080"), (-.4, .8, "3f3a70"), (-.8, .45, "37325f"), (-1.25, .08, "4a4080")): [V_.append((math.sin(j * 2 * math.pi / seg) * r * q * (1 + .24 * (g.random() - .5)), t * r + (.0 if t == 0 else (g.random() - .5) * .3 * r * .4), math.cos(j * 2 * math.pi / seg) * r * q * (1 + .24 * (g.random() - .5)))) or C.append(lin(c)) for j in range(seg)]
    m.raw([(0, .25, 0)] + V_[:seg], [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)], "7a68d0"); m.raw(V_, [q for u in range(4) for j in range(seg) for q in ((u * seg + j, (u + 1) * seg + j, u * seg + (j + 1) % seg), (u * seg + (j + 1) % seg, (u + 1) * seg + j, (u + 1) * seg + (j + 1) % seg))], np.array(C))
    [m.crystal(math.sin(a) * r * .5, -r * .7, math.cos(a) * r * .5, .3 * r / 4, -1.6 * r / 4, "a85af8", "e8c8ff", .9) for a in (1, 3, 5)]; t = m.T.copy(); m.T = t @ M().on(-r * .2, .1, -r * .2, 30, r / 9).T; [m.lathe(x, 0, z, [(.8, 0, EV["stone"]), (.5, .5, "9a98d4"), (.45, h, "9a98d4")], 9) for x, z, h in ((-3, 0, 6), (0, -3, 4), (3, 1, 7), (3, -3, 2.4))]; m.arch(6, 8, 1.2, 3.4, 6, "54548c", z=-1, point=.7, trim="9a98d4", seg=10, yaw=70); m.T = t; tt = m.T.copy(); m.T = tt @ M().on(r * .45, 0, r * .3, 0, r / 10).T; tree(m, .45, 6, "4a4080", [("5a8af8"), "6ac0ff"], .9, k, limbs=5, glow=.35, roots=4); m.T = tt


@K("town/evernight/window_wall", 3500)
def _(m, i): w, h2 = "54548c", "9a98d4"; m.box(-4, -1.5, 0, 2, 15.5, 1.4, w, bev=.1); m.box(4, -1.5, 0, 2, 13, 1.4, w, bev=.1); m.box(0, -1.5, 0, 6.2, 3.4, 1.4, w, bev=.1); m.window(0, 1.9, .3, 5.4, 9.6, h2, EV["vio"]); m.window(0, 1.9, -.3, 5.4, 9.6, h2, EV["vio"], yaw=180); m.box(-1.6, 11.4, 0, 3.6, 2.4, 1.3, w, bev=.1); [m.rock(x, y, 0, 1.1, .9, .9, w, seed=k) for k, (x, y) in enumerate(((1.6, 13), (2.8, 14.2), (.4, 15)))]; sb(m, 0, 0, 5, .8, -1.5, 13)


# ---------------------------------------------------------------- what the city's hill asked for besides (mine)
@K("town/aurenhal/wall_foot", 900)
def _(m, i):
    """A bench of stone along the foot of a terrace wall, flower troughs on it: it covers the teeth where the ground's 2 m points run up to the wall."""
    m.box(0, -1, 1.12, 10.05, 1.42, 1.18, "c9bdc2", bev=.05); m.box(0, .42, 1.14, 10.05, .1, 1.34, "eee4da", bev=.03); [m.box(x, -1, 1.72, .5, 1.42, .14, "ddd0cc", bev=.03) for x in (-5, -2.5, 0, 2.5)]
    g = np.random.default_rng(11); GREEN = ["5f9a4e", "78b85c", "4f8a50", "8cc86a"]
    for x, w, c in ((-3.4, 2.3, ["f7a0c8", "ffc8e0", "fff0f6"]), (2.6, 1.7, ["ffd45c", "fff2b0", "ff9e5c"])):
        m.box(x, .5, .92, w, .26, .52, "cdbfc4", bev=.04)
        for k in range(int(w / .3)): q = x - w / 2 + .2 + k * .3; m.leaves(q, .86, .92, .24, 6, GREEN, g, .17); m.leaves(q + .1, 1.0, .95, .2, 3, c, g, .12)
    sb(m, 0, 1.13, 5.03, .66, -1, .5)


@K("town/aurenhal/terrace_walk", 1500)
def _(m, i): m.box(0, 3.55, -2.6, 10.05, .5, 3.4, "cdc1bf", bev=.04); [m.box(-4 + 2 * k, 4.05, -2.6, 1.86, .02, 3.1, ["cbbeba", "c2b4b4"][k % 2], bev=.006) for k in range(5)]; sb(m, 0, -2.6, 5.02, 1.7, 3.5, 4.06)


@K("town/aurenhal/canal", 700)
def _(m, i):
    W = ("58d0e4", .3)
    for s in (-1, 1): m.box(s * 2.0, -.8, 0, .55, 1.3, 8.04, "f0e4e2", bev=.06); m.box(s * 2.0, .5, 0, .7, .12, 8.04, "fbf4ee", bev=.04); sb(m, s * 2.0, 0, .32, 4.02, -.8, .62)
    m.box(0, -.6, 0, 3.5, .92, 8.04, W, bev=.004); [m.ball(-1.5 + 1.0 * (k % 4) * .9, .33, -3.4 + k * 1.15, .16 + .06 * (k % 3), ("a8f0f4", .5), 6, .12) for k in range(6)]; sb(m, 0, 0, 1.75, 4.02, -.8, .1)


@K("town/aurenhal/canal_basin", 700)
def _(m, i):
    W = ("58d0e4", .3); m.lathe(0, 0, 0, [(4.6, -.8, "d9cfd6"), (4.6, .45, "f0e4e2"), (4.65, .62, "fbf4ee"), (3.95, .62, "fbf4ee"), (3.95, .2, "d9cfd6")], 28, cap=False); m.lathe(0, .24, 0, [(3.98, 0, W), (3.98, .08, W)], 28); sr(m, 0, 0, 4.6, -.8, .62)


@K("town/aurenhal/bridge_pier", 3000)
def _(m, i): m.lathe(0, 0, 0, [(3.6, -9, "c8bcc6"), (3.2, -5.5, "e0d4da"), (2.7, -4.8, "f2e8e2"), (2.5, -.9, "f2e8e2"), (3.0, -.5, "fbf4ee"), (3.0, 0, "fbf4ee"), (2.7, .02, "e6dade")], 18); sr(m, 0, 0, 3.0, -9, .02)


@K("town/stiltmere/deck", 1200)
def _(m, i):
    g = np.random.default_rng(4); [m.box(0, 1.02, -3.75 + k * .5, 8.04, .18, .46, ["8f7458", "a08464", "7d664e"][int(g.integers(3))], bev=.03) for k in range(16)]; [m.box(x, .8, 0, .22, .24, 8.0, "6a5440", bev=.04) for x in (-3.4, 0, 3.4)]
    [m.lathe(x, -4, z, [(.2, 0, "5c4a3c"), (.17, 5.0, "7a624c")], 7) for x in (-3.4, 0, 3.4) for z in (-3.4, 0, 3.4)]; sb(m, 0, 0, 4.02, 4.02, .8, 1.2)


@K("town/anvilrest/great_bell", 900)
def _(m, i):
    [m.box(s * 1.9, -1, 0, .7, 6.2, .9, "9a86b4", taper=.12, bev=.1) for s in (-1, 1)]; m.box(0, 5.0, 0, 5.2, .7, 1.1, "b4a0cc", bev=.12); m.box(0, 5.7, 0, 3.0, .4, .8, GOLD, bev=.08); m.lathe(0, 2.6, 0, [(1.25, 0, GOLD), (1.15, .2, GOLD), (.85, .7, "f0c860"), (.7, 1.5, GOLD), (.35, 2.0, GOLD), (.1, 2.15, GOLD)], 16); m.ball(0, 2.55, 0, .24, "8a6a30", 8); m.box(0, 4.7, 0, .16, .4, .16, "6a5440"); [sb(m, s * 1.9, 0, .4, .5, -1, 5.7) for s in (-1, 1)]
