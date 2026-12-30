"""The stand-ins, 3: lairs, ruins, wonders, and the nature that places use. Read standins.py first. Owner: Chuck."""
from towns import *

SB, MW, DS, GS, MV, FF, SC, EN = "ruins/sunblossom/", "ruins/moonwhisper/", "ruins/dragonspine/", "ruins/goldsands/", "ruins/mistveil/", "ruins/frostfang/", "ruins/stormcoast/", "ruins/evernight/"
SLIME, HONEY = ("7fe84a", .75), ("ffb52e", .8)


def rocks(m, pts, c, top=None, seed=0, solid=True):
    """pts: (x, z, w, h) or (x, z, w, h, y)"""
    for k, p in enumerate(pts):
        x, z, w, h = p[:4]; y = p[4] if len(p) > 4 else -.6; m.rock(x, y, z, w, h, w * (.8 + .3 * ((k * 7 + seed) % 5) / 5), shade(c, .07 * math.sin(k * 2.3 + seed)), top=top, seed=seed + k)
        if solid and y < 1: sr(m, x, z, w * .42, -1, h + y)


# ---------------------------------------------------------------- Sunblossom
@K(SB + "goblin_hut", 420)
def _(m, i):
    for k in range(11):
        a = math.radians(38 + k * 28.4); m.tube([(math.sin(a) * 2.2, -.4, math.cos(a) * 2.2), (math.sin(a) * 1.7, 2.2, math.cos(a) * 1.7), (-math.sin(a) * .3, 4.3, -math.cos(a) * .3)], .1, "7a5a38", 5, .05)
        if k < 10: b = a + math.radians(28.4); m.raw([(math.sin(a) * 2.1, 0, math.cos(a) * 2.1), (math.sin(b) * 2.1, 0, math.cos(b) * 2.1), (math.sin(b) * 1.65, 2.2, math.cos(b) * 1.65), (math.sin(a) * 1.65, 2.2, math.cos(a) * 1.65), (0, 3.8, 0)], [(0, 1, 2), (0, 2, 3), (3, 2, 4), (0, 2, 1), (0, 3, 2), (3, 4, 2)], ["b88a50", "8fa050", "a8703f"][k % 3])
    m.box(1.5, .7, 1.75, .9, 1.0, .08, "5b8fd6", yaw=40, bev=.02); m.ball(-.9, 2.6, 1.6, .25, "f4ecd8", 7); m.tube([(-1.1, .0, 1.9), (0, 2.1, 2.1), (1.1, 0, 1.9)], .09, "f0e6cc", 6); lantern(m, .9, 2.4, 2.0, ("9fff5a", .9), .8); sr(m, 0, -.2, 1.9, -.5, 3.6)


@K(SB + "goblin_totem", 420)
def _(m, i): m.lathe(0, 0, 0, [(.42, -.6, "6a4a2e"), (.38, 2.4, "8a6238")], 8); m.ball(0, 2.9, 0, .72, "7fae3f", 10, .85); [m.ball(s * .28, 3.05, .55, .17, ("fff04a", .9), 7) for s in (-1, 1)]; m.box(0, 2.5, .6, .8, .16, .14, "3a2a28", bev=.02); [m.lathe(-.3 + .15 * k, 2.5, .68, [(.05, 0, "fff6e0"), (.005, .16, "fff6e0")], 4, smooth=False) for k in range(5)]; [m.raw([(s * .5, 3.1, 0), (s * 1.4, 3.6, -.1), (s * .6, 2.8, 0)], [(0, 1, 2), (0, 2, 1)], "94c24a") for s in (-1, 1)]; m.lathe(0, 3.4, 0, [(.5, 0, "9aa0b0"), (.52, .35, "9aa0b0"), (.05, .5, "9aa0b0")], 9); [m.tube([(q * .1, 3.8, 0), (q * .35, 4.6, -.1)], .05, ["e0483a", "ffb636", "3f9ac0"][q + 1], 4, .02) for q in (-1, 0, 1)]; sr(m, 0, 0, .5, 0, 3.6)


@K(SB + "goblin_fence", 260)
def _(m, i): [m.lathe(-1.4 + k * .35, 0, 0, [(.09, -.5, "7a5a38"), (.08, 1.3 + .5 * math.sin(k * 2.7) ** 2, "9a7446"), (.01, 1.75 + .5 * math.sin(k * 2.7) ** 2, "c8a878")], 6, lean=(.12 * math.sin(k * 3.1), 0)) for k in range(9)]; m.tube([(-1.5, .6, .09), (0, .72, .1), (1.5, .58, .09)], .05, "8a6238", 5); m.tube([(-1.5, 1.1, .09), (0, 1.0, .1), (1.5, 1.15, .09)], .05, "8a6238", 5); sb(m, 0, 0, 1.5, .2, 0, 1.8)


@K(SB + "grotto_mouth", 1500)
def _(m, i):
    c = "8a9a86"; P = [(7.0, 0, 6, 10), (-7.0, 0, 6, 11), (8.6, 3, 5, 6), (-8.8, 3.4, 5, 7), (6.4, -4, 7, 11), (-6.4, -4, 7, 11)]; rocks(m, P, c, "8fc05a", 3); rocks(m, [(0, -.5, 10, 6, 7.2), (3.8, .5, 7, 6, 6.4), (-3.8, .5, 7, 6, 6.6), (0, -4.5, 12, 6.4, 7.2)], c, "8fc05a", 9, False); g = np.random.default_rng(1)
    for k in range(16): x = -3.2 + 6.4 * k / 15; h = .5 + 2.2 * g.random(); m.lathe(x, 7.6 - h, 3.2 - .3 * abs(x), [(.03, -.2, SLIME), (.16, .1, SLIME), (.10, h * .5, SLIME), (.3, h + .5, SLIME)], 6)
    [m.lathe(x, -.05, z, [(r, 0, SLIME), (r * .8, .12, ("a8ff6a", .8)), (.01, .16, ("a8ff6a", .8))], 11) for x, z, r in ((-1.8, 4.4, 1.5), (2.0, 1.4, 1.1), (.4, 6.0, .8))]; [m.ball(x, y, z, .7 + .4 * g.random(), ["6fae44", "8cc85a", "5a9a48"][k % 3], 7, .7) for k, (x, y, z) in enumerate(((-5, 8.5, 3), (4.6, 9, 3), (0, 12.6, 1), (6.8, 9.4, 1), (-7.6, 9.8, 1), (2, 12, 2)))]


@K(SB + "gloop_throne", 700)
def _(m, i):
    m.lathe(0, -.1, 0, [(4.3, 0, SLIME), (3.6, .5, ("9aff5a", .75)), (2.6, 1.1, SLIME), (1.8, 1.9, ("9aff5a", .75)), (1.4, 2.4, SLIME)], 14); g = np.random.default_rng(4); m.box(0, 1.6, -.2, 2.6, 1.0, 1.6, "f4f0ea", bev=.35); m.box(0, 2.2, -.2, 2.0, .45, 1.0, SLIME, bev=.1); m.box(0, 2.2, -1.2, 3.0, 2.8, .5, "c9a03a", taper=.3, bev=.1); m.box(0, 4.8, -1.2, 1.2, .8, .4, "f0c84a", bev=.1); wheel(m, 2.6, 1.6, .4, .8, "8a5a3a", 30); [m.tube([(s * 2.2, .4, -1.6), (s * 2.8, 3.0, -1.2), (s * 1.6, 5.0, -.8)], .22, "f4ecd4", 7, .05) for s in (-1, 1)]
    for k in range(50): a = g.random() * 6.28; r = 1.8 + g.random() * 2.2; m.box(math.sin(a) * r, .1 + (4.3 - r) * .45, math.cos(a) * r, .24, .07, .24, ("ffd24a", .25), yaw=g.random() * 90, bev=.02)
    sr(m, 0, 0, 3.4, 0, 1.2); sb(m, 0, -.6, 1.8, 1.2, 0, 4)


@K(SB + "root_arch", 1200)
def _(m, i): c = "7a5a42"; m.tube([(-7, -1.5, 0), (-6, 3, .4), (-3.4, 6.6, .2), (0, 7.9, 0), (3.6, 6.8, -.3), (6, 3.2, 0), (7.2, -1.5, .3)], 1.35, c, 11, 1.0); m.tube([(-7.4, -1, 1.6), (-5.4, 3.4, 1.4), (-1, 7.0, .9), (3, 8.6, .4)], .6, shade(c, .1), 8, .25); m.tube([(7.4, -1, -1.4), (5.6, 4, -1.0), (2, 7.6, -.8), (-3, 8.8, -.2)], .55, shade(c, -.1), 8, .2); [m.tube([(x, 7.2 - abs(x) * .3, .2), (x + .3, 5.6 - abs(x) * .3, .4), (x + .1, 4.6, .3)], .12, shade(c, .15), 5, .03) for x in (-2.2, -.8, .9, 2.4)]; g = np.random.default_rng(3); [m.ball((g.random() - .5) * 11, 8.4 - abs(k - 7) * .32, (g.random() - .5) * 1.6, .6 + .4 * g.random(), ["7fc04a", "9ad05a", "5fa848"][k % 3], 7, .5) for k in range(15)]; [sr(m, s * 6.4, .1, 1.9, -1, 6) for s in (-1, 1)]


@K(SB + "ram_stone", 420)
def _(m, i): m.rock(0, -.6, 0, 3.0, 4.2, 2.7, "b8aeb4", top="9ac05a", seed=5); [m.box(-.5 + .5 * k, 1.0 + .3 * (k % 2), 1.2, .12, 1.1, .3, "8a8090", bev=.03) for k in range(3)]; sr(m, 0, 0, 1.45, -1, 3.4)


@K(SB + "comb_arch", 1500)
def _(m, i):
    for ring in range(2):
        for k in range(15): a = math.pi * k / 14; R = 5.2 + 1.5 * ring; x, y = -math.cos(a) * R, 3.0 + math.sin(a) * (6.6 + 1.5 * ring); m.on(x, y, 0, 0, 1, 90); m.lathe(0, -1.6 + .3 * ring, 0, [(1.08, 0, "d8932e"), (1.08, 3.0 - .6 * ring, "f0b040"), (.78, 3.0 - .6 * ring, "f8cc60"), (.76, 2.7 - .6 * ring, HONEY if (k + ring) % 3 else "b87420")], sides=6); m.on()
    for s in (-1, 1): [m.lathe(s * (5.2 + .9 * (k % 2)), k * 1.0 - 1.2, .4 * (k % 2), [(1.2, 0, "e0a038"), (1.25, 1.1, "f0b848")], 6, smooth=False) for k in range(5)]; sr(m, s * 5.6, 0, 1.7, -1, 5)
    [m.lathe(x, 9.2 - h, .2, [(.02, -.1, HONEY), (.17, .15, HONEY), (.08, h * .5, HONEY), (.2, h, HONEY)], 6) for x, h in ((-2.4, 1.6), (-.6, 2.6), (1.3, 1.9), (2.8, 1.2))]


@K(SB + "comb_throne", 900)
def _(m, i): [m.lathe(x * 1.7, -.4, z * 1.5 - abs(x) * -.3, [(1.0, 0, "d8932e"), (1.0, h, "f4bc4a"), (.72, h, "f8d070"), (.7, h - .2, HONEY)], 6, smooth=False) for x, z, h in ((-2, 0, 3.2), (-1, -.6, 6.4), (0, -.9, 11), (1, -.6, 7.4), (2, 0, 3.8), (-1, .6, 1.2), (0, .3, 2.0), (1, .6, 1.2), (-2, 1.1, .8), (2, 1.1, .8))]; sb(m, 0, -.7, 4.2, 1.9, -.5, 4)


# ---------------------------------------------------------------- Moonwhisper
MOON = ("9fe8ff", .85)


@K(MW + "moon_well", 500)
def _(m, i): m.solids += [["r", 0, 0, 3.0, -1, .25], ["r", 0, 0, 2.4, -1, .5], ["r", 0, 0, 1.9, 0, 1.15]]; m.lathe(0, 0, 0, [(3.0, -.8, "8a84a8"), (3.0, .25, "a8a2c4"), (2.4, .26, "a8a2c4"), (2.4, .5, "b8b2d4"), (1.9, .5, "9a94b8"), (1.95, 1.15, "c8c2e0"), (1.6, 1.15, "c8c2e0"), (1.55, .95, "8a84a8")], 20, cap=False); m.lathe(0, .98, 0, [(1.58, 0, MOON), (.6, .02, ("e8fcff", .97))], 20); [m.box(math.sin(a) * 2.7, .25, math.cos(a) * 2.7, .3, .03, .5, ("7fe8f0", .9), yaw=math.degrees(a), bev=.005) for a in np.linspace(0, 6.283, 9)[:-1]]


def web(m, pts, c=("e8f0ff", .35), hub=None):
    """A sheet of web between points round about: threads and faint panes."""
    P = np.array(pts, float); h = np.array(hub) if hub is not None else P.mean(0); n = len(P); cols = [("9fd8f8", .4), ("c8a8f8", .4), ("f8b8e0", .4), ("a8f0e0", .4)]
    for k in range(n):
        a, b = P[k], P[(k + 1) % n]; m.tube([tuple(h), tuple(a)], .035, c, 3)
        for t in (.3, .55, .8, 1.0): u, v = h + (a - h) * t, h + (b - h) * t; mid = (u + v) / 2 * .97 + h * .03; m.tube([tuple(u), tuple(mid), tuple(v)], .025, c, 3)
        for q, (t0, t1) in enumerate(((.3, .55), (.55, .8))):
            if (k + q) % 2: V_ = [h + (a - h) * t0, h + (b - h) * t0, h + (b - h) * t1, h + (a - h) * t1]; m.raw([tuple(x) for x in V_], [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)], cols[(k + q) % 4])


@K(MW + "web_arch", 1500)
def _(m, i): c = "5a4a6a"; [m.tube([(s * 6.4, -1, 0), (s * 6.6, 4, .3), (s * 5.4, 9, 0), (s * 2.4, 12.6, 0), (-s * .6, 13.4, .3 * s)], 1.1, c, 9, .25) for s in (-1, 1)]; [m.tube([(s * 6.2, 7, 0), (s * 8.2, 10, .6)], .4, c, 6, .08) for s in (-1, 1)]; web(m, [(-5.2, 8, .1), (-3, 6.6, .3), (0, 6.2, .4), (3, 6.6, .3), (5.2, 8, .1), (3.6, 11.4, 0), (0, 12.8, 0), (-3.6, 11.4, 0)], hub=(0, 9.4, .4)); [web(m, [(s * 3.2, .4, .2), (s * 6, .2, 0), (s * 6.2, 6, 0), (s * 4, 6.8, .2)]) for s in (-1, 1)]; [sr(m, s * 6.4, 0, 1.4, -1, 9) for s in (-1, 1)]; [sb(m, s * 4.6, 0, 1.4, .3, 0, 6) for s in (-1, 1)]


@K(MW + "web_pillar", 900)
def _(m, i): m.lathe(0, 0, 0, [(1.4, -1, "5a4a6a"), (1.0, 1, "6a5a7a"), (.8, 7, "6a5a7a"), (.9, 12.4, "5a4a6a"), (.1, 13, "5a4a6a")], 10); [m.lathe(0, y, 0, [(r, 0, ("e8ecff", .2)), (r + .22, .5, ("f4f6ff", .25)), (r, 1.1, ("e8ecff", .2))], 10, cap=False, lean=(.1, 0)) for y, r in ((1, 1.0), (3.2, .95), (4.6, .9), (7.4, .85), (9.6, .9))]; web(m, [(0, 12, 0), (2, 9.6, .4), (1.7, 5.6, .2), (0, 4, 0)]); web(m, [(0, 11, 0), (-1.9, 8, -.3), (-1.6, 3.6, .2), (0, 2, 0)]); sr(m, 0, 0, 1.15, -1, 12)


@K(MW + "eggs", 420)
def _(m, i): [m.ball(x, r * .75, z, r, (c, .5), 9, 1.25, low=("e8e0f8", .2)) for x, z, r, c in ((0, 0, .85, "d8a8ff"), (.95, .4, .6, "f0b0e8"), (-.85, .5, .65, "b8b0ff"), (.3, 1.0, .5, "f0b0e8"), (-.3, -.9, .7, "d8a8ff"), (.9, -.7, .45, "b8b0ff"))]; [m.tube([(math.sin(a) * 1.6, 0, math.cos(a) * 1.6), (math.sin(a) * .6, .9, math.cos(a) * .6)], .03, ("f0f4ff", .3), 3) for a in np.linspace(0, 6.28, 10)]; sr(m, 0, 0, 1.2, 0, 1.6)


@K(MW + "hollow_tree", 3000)
def _(m, i):
    n = 40; g = np.random.default_rng(3); L = [(17.5, -3), (16.0, 0), (14.6, 5), (14.0, 11), (13.6, 18), (12.6, 25), (11.0, 33)]; c = "6a5a72"; ph = g.random(n) * 6.28
    for j in range(len(L) - 1):
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; mid = ((a0 + a1) / 2 + math.pi) % (2 * math.pi) - math.pi; y0, y1 = L[j][1], L[j + 1][1]
            if abs(mid) < .34 and y1 <= 11: continue
            if abs(mid) < .20 and y1 <= 18: continue
            if j == len(L) - 2 and k % 7 in (2, 3, 5): continue
            f = lambda a, r, k_: r * (1 + .07 * math.sin(k_ * 1.9) + .04 * math.sin(k_ * .8 + 1)); P = [(math.sin(a) * f(a, r, kk) + (y * .06), y, math.cos(a) * f(a, r, kk)) for a, r, y, kk in ((a0, L[j][0], y0, k), (a1, L[j][0], y0, k + 1), (a1, L[j + 1][0], y1, k + 1), (a0, L[j + 1][0], y1, k))]
            P = [(x if not (kk == n) else x, y, z) for (x, y, z), kk in zip(P, (k, k + 1, k + 1, k))]; Q = [(x * .9, y, z * .9) for x, y, z in P]; q = shade(c, .09 * math.sin(k * 2.1) + .02 * j)
            m.raw(P, [(0, 1, 2), (0, 2, 3)], q); m.raw(Q, [(0, 2, 1), (0, 3, 2)], shade(q, -.12)); m.raw([P[3], P[2], Q[2], Q[3]], [(0, 1, 2), (0, 2, 3)], shade(q, .15))
            for e, w in ((0, -1), (1, 1)):
                e3 = 3 if e == 0 else 2; m.raw([P[e], P[e3], Q[e3], Q[e]], [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)], shade(q, .1)) if (abs(mid) < .5 or j == len(L) - 2) else None
    for k in range(9): a = .55 + k * .65; m.tube([(math.sin(a) * 13.6, 6, math.cos(a) * 13.6), (math.sin(a) * 17, 2.4, math.cos(a) * 17), (math.sin(a + .1) * 21, -1.5, math.cos(a + .1) * 21)], 1.7, shade(c, -.05), 8, .5); sr(m, math.sin(a) * 16.6, math.cos(a) * 16.6, 1.9, -2, 4)
    for k, (a, L_) in enumerate(((.9, 15), (2.4, 18), (3.6, 13), (5.0, 17), (4.2, 11))): m.tube([(math.sin(a) * 11, 27, math.cos(a) * 11), (math.sin(a) * (12 + L_ * .4), 33, math.cos(a) * (12 + L_ * .4)), (math.sin(a) * (11 + L_ * .8), 39 - k, math.cos(a) * (11 + L_ * .8))], 1.5, shade(c, .05), 7, .2)
    for k in range(14): a = .5 + k * .41; y = 2 + (k * 3.7) % 20; r = 14.9 - y * .09; m.tube([(math.sin(a) * r, y, math.cos(a) * r), (math.sin(a + .03) * r, y + 1.6, math.cos(a + .03) * r), (math.sin(a - .02) * r, y + 3.4, math.cos(a - .02) * r)], .17, ("5fb8ff", .95), 4, .04)
    [m.tube([(x - 6 * s0, 14.6 - .5 * q, 13.6), (0, 16.6 - .6 * q, 14.4), (x + 6 * s0, 14.4 - .5 * q, 13.6)], .5, c, 6) for q, (x, s0) in enumerate(((0, 1), (0, .8)))]
    for k in range(n):
        a = math.radians(k * 9)
        if abs((a + math.pi) % (2 * math.pi) - math.pi) < .33: continue
        sb(m, math.sin(a) * 14.2, math.cos(a) * 14.2, 1.3, 1.1, -3, 24, math.degrees(a))


@K(MW + "heart_root", 900)
def _(m, i): m.ball(0, 2.6, 0, 1.3, ("8fd8ff", .97), 14); [m.tube([(math.sin(a) * 4, -.6, math.cos(a) * 4), (math.sin(a + .3) * 2.6, 1.6, math.cos(a + .3) * 2.6), (math.sin(a + .9) * 1.6, 3.6, math.cos(a + .9) * 1.6), (math.sin(a + 1.8) * .7, 4.9, math.cos(a + 1.8) * .7)], .42, shade("5a4a6a", .08 * (k % 3)), 7, .12) for k, a in enumerate(np.linspace(0, 6.283, 9)[:-1])]; sr(m, 0, 0, 2.6, -1, 5)


# ---------------------------------------------------------------- Dragonspine
def skull(m, x, y, z, s=1., yaw=0, c="f0e6d2", eye=("ff7a3a", .9), horns=0.):
    t = m.T.copy(); m.T = t @ M().on(x, y, z, yaw, s).T; m.ball(0, .55, -.1, .55, c, 10, .9); m.box(0, .02, .3, .62, .5, .6, c, bev=.12); [m.ball(q * .23, .58, .36, .15, eye, 7) for q in (-1, 1)]; [m.box(-.2 + .13 * k, -.02, .56, .09, .16, .08, "fff8e8", bev=.02) for k in range(4)]
    if horns: [m.tube([(q * .45, .8, -.1), (q * .95, 1.0, 0), (q * 1.2, 1.55 * horns, .15)], .14, shade(c, -.1), 6, .02) for q in (-1, 1)]
    m.T = t


@K(DS + "skull_gate", 1500)
def _(m, i):
    for s in (-1, 1): m.tube([(s * 5.6, -1.5, 0), (s * 6.4, 4, .2), (s * 4.4, 8.8, .2), (s * .9, 10.6, 0)], .9, "f0e6d2", 9, .12); m.rock(s * 6, -1, 0, 3.6, 3.4, 3.4, "9a88b4", seed=4 + s); sr(m, s * 5.9, 0, 1.9, -1, 8); [skull(m, s * 5.0, 2.2 + 1.6 * k, 1.2 + .2 * k, .9, s * -14) for k in range(2)]; m.tube([(s * 4.6, -1, 1.6), (s * 4.8, 3, 2.2), (s * 3.6, 5.4, 2.4)], .3, "e8dcc4", 7, .04); m.lathe(s * 7.4, 0, 1.4, [(.12, -.5, "5a4a42"), (.08, 6, "5a4a42")], 6); m.cloth(lambda u, v, s=s: (s * 7.4 + (u - .5) * 1.4, 5.8 - v * 3, 1.5), 3, 5, "b83a34")
    skull(m, 0, 8.8, .8, 3.0, horns=1.2)


@K(DS + "gorrok_throne", 1200)
def _(m, i): rocks(m, [(0, -1.6, 7, 6), (-3.4, -.6, 3.6, 4.6), (3.4, -.6, 3.6, 5)], "9484ac", None, 5, False); m.box(0, -.5, 1.2, 5.4, 1.3, 4, "8a7aa4", bev=.3); m.box(0, .8, .8, 3.6, 1.3, 2.6, "a08cb8", bev=.3); [m.tube([(s * 2.6, 1, -1.2), (s * 4.4, 5, -1), (s * 2.8, 9.4, -.4)], .5, "f0e6d2", 8, .06) for s in (-1, 1)]; skull(m, 0, 5.2, -1.0, 2.0, horns=1.1); [skull(m, x, y, z, .8, x * 9) for x, y, z in ((-2.4, .8, 2.6), (2.4, .8, 2.6), (-3.2, .1, 2.8), (3.3, .1, 2.6), (1.6, .8, 3.1))]; m.cloth(lambda u, v: ((u - .5) * 3, 2.12 + .02 * math.sin(u * 9) - .5 * max(0, v - .7), .0 + v * 2.4), 4, 5, "a83a34", part=None); sb(m, 0, -.2, 4.2, 3.2, -1, 2)


@K(DS + "vault_gate", 2200)
def _(m, i):
    w = "8f84ae"; m.arch(17, 16, 5, 8, 11, w, foot=2, point=0, trim="d0803f", seg=8); m.box(0, 15.8, 0, 18.4, 1.4, 6, "7a709c", bev=.2); [m.box(s * 8.2, -2, .6, 3, 17, 5, "7a709c", taper=.3, bev=.2) for s in (-1, 1)]; [m.box(s * 6.2, 3 + 3 * k, 2.6, 1.6, 1.6, .2, "d0803f", bev=.05) for s in (-1, 1) for k in range(3)]; m.box(0, 12.4, 2.7, 3.2, 2.4, .3, "d0803f", bev=.1); m.ball(0, 13.6, 2.9, .7, ("ff9af0", .95), 10)
    [m.crystal(x, y, z, r, h, c, "ffe8ff", .85, l) for x, y, z, r, h, c, l in ((-10.4, -.5, 1.6, 1.3, 9, "f06ad0", (-.12, .1)), (-8.8, -.5, 3.2, .8, 5, "f58ae0", (-.3, .3)), (10.2, -.5, 1.8, 1.5, 11, "f06ad0", (.12, .06)), (8.6, -.5, 3.6, .7, 4.4, "a88af8", (.3, .3)), (5.2, 14.5, 1.6, .9, 5.4, "f58ae0", (.3, .2)), (-3.4, 16, 1, .8, 4.6, "f06ad0", (-.25, .1)), (7.2, 9, 2.8, .5, 2.8, "f58ae0", (.3, .6)))]; [sb(m, s * 7.6, 0, 3.4, 2.9, -2, 16) for s in (-1, 1)]; [sr(m, s * 10.2, 1.8, 1.5, -1, 7) for s in (-1, 1)]


@K(DS + "vault_pillar", 1500)
def _(m, i): w = "8f84ae"; m.box(0, -1, 0, 3.8, 2.4, 3.8, "7a709c", bev=.2); m.box(0, 1.4, 0, 2.6, 3.4, 2.6, w, bev=.35); m.box(0, 8.4, 0, 2.6, 4.2, 2.6, w, bev=.35); m.box(0, 12.6, 0, 3.8, 1.4, 3.8, "7a709c", bev=.2); [m.box(sx * 1.1, 4.8, sz * 1.1, .45, 3.7, .45, "d0803f", bev=.05) for sx in (-1, 1) for sz in (-1, 1)]; m.crystal(0, 4.6, 0, .85, 4.0, "f06ad0", "ffe0fc", .95); sb(m, 0, 0, 1.9, 1.9, -1, 14)


@K(DS + "storm_nest", 1800)
def _(m, i):
    g = np.random.default_rng(6)
    for k in range(80):
        a = .42 + (6.283 - .84) * g.random(); r = 8.7 + 1.9 * g.random(); y = .1 + 3.4 * g.random() * (1 - abs(r - 9.5) * .25); t = a + 1.57 + (g.random() - .5) * .7; L = 2 + 2.4 * g.random(); x, z = math.sin(a) * r, math.cos(a) * r; m.tube([(x - math.sin(t) * L, y - .4 * g.random(), z - math.cos(t) * L), (x + math.sin(t) * L, y + .9 * g.random(), z + math.cos(t) * L)], .16 + .16 * g.random(), ["7a5a4a", "8f7058", "6a5058", "f0e6d2", "a88a6a"][k % 5], 5, .06)
    [sb(m, math.sin(a) * 9.6, math.cos(a) * 9.6, 1.6, 1.1, -1, 2.8, math.degrees(a)) for a in np.linspace(.5, 5.78, 17)]; [m.ball(x, .8, z, .9, c, 10, 1.25) for x, z, c in ((-2.4, -5.8, "b8d8f8"), (-.6, -6.4, "d0c0f0"), (1.4, -5.8, "b8d8f8"))]; [sr(m, x, z, .8, 0, 1.8) for x, z in ((-2.4, -5.8), (-.6, -6.4), (1.4, -5.8))]


@K(DS + "storm_spike", 2500)
def _(m, i): m.lathe(0, 0, 0, [(2.0, -1.5, "8a7aa4"), (1.5, 1, "9a88b4"), (.95, 8, "a898c0"), (.4, 14.6, "b8a8cc"), (.05, 18, ("9fe0ff", .95))], 7, smooth=False, lean=(.03, .02)); [m.tube([(math.sin(a) * 1.5, .5, math.cos(a) * 1.5), (math.sin(a + .5) * 1.15, 6, math.cos(a + .5) * 1.15), (math.sin(a + 1.1) * .5, 13.6, math.cos(a + 1.1) * .5)], .12, "e08a4a", 5, .05) for a in (0, 2.1, 4.2)]; m.ball(.4, 17.2, .3, .3, ("c8f0ff", .98), 7); sr(m, 0, 0, 1.5, -1, 16)


# ---------------------------------------------------------------- Goldsands
@K([GS + "wagon_wreck"], 500)
def _(m, i): m.on(0, .2, 0, 0, 1, 6, 14); m.box(0, .6, 0, 1.9, .2, 4.2, "a8743c", bev=.03); [m.box(s * .95, .8, 0, .1, .6, 4.0, "b98552", bev=.02) for s in (-1, 1)]; [m.tube([(math.cos(a) * 1.0, .9 + math.sin(a) * 1.5, z) for a in np.linspace(0, 3.14, 7)], .05, "8a5a34", 5) for z in (-1.8, -.6, .7, 1.9)]; m.raw([(math.cos(a) * 1.03, .9 + math.sin(a) * 1.54, z) for z in (-1.9, .4) for a in np.linspace(.2, 2.6, 6)], [q for k in range(5) for q in ((k, k + 1, k + 6), (k + 1, k + 7, k + 6), (k, k + 6, k + 1), (k + 1, k + 6, k + 7))], "f4e2bc"); wheel(m, -1.1, .55, -1.4, .75, "8a5a34"); m.on(); wheel(m, 1.7, .1, 1.6, .75, "8a5a34", 60); [m.lathe(x, 0, z, [(.2, 0, "d8704a"), (.32, .3, "d8704a"), (.14, .6, "e08a60")], 8) for x, z in ((1.6, -.8), (1.9, .2))]; sb(m, 0, 0, 1.3, 2.3, 0, 2)


@K(GS + "rock_gate", 2600)
def _(m, i): c = "d8854e"; rocks(m, [(8.6, 0, 7.6, 11), (-8.8, 0, 8, 12), (10.6, 2.4, 5.4, 6), (-11, -2, 5, 7), (7.6, -2.6, 5.6, 13), (-7.8, 2.2, 5.6, 13)], c, "f0b070", 3); rocks(m, [(6.2, 0, 8, 6, 9.4), (-6.2, 0, 8, 6, 10), (0, .3, 10.5, 5, 12.4), (2.8, -.4, 7, 4, 13)], c, "f0b070", 12, False); [m.lathe(0, 0, 0, [], 3) for _ in ()]


def king(m, c, broken=False):
    m.box(0, -1.5, 0, 9, 3.4, 10, shade(c, -.1), bev=.3); m.box(0, 1.9, -.6, 7, 1.0, 7, c, bev=.2); [m.box(s * 1.5, 2.6, .4 + s * .7, 2.0, 7.4, 2.4, c, taper=.2, bev=.5) for s in (-1, 1)]; m.box(0, 9, 0, 5.0, 3.4, 3.0, "e0b060", taper=-.3, bev=.4); m.box(0, 12, 0, 5.8, 5.0, 3.4, c, taper=-.35, bev=.8)
    m.box(-3.9, 9.6, .2, 1.7, 7.2, 2.0, c, bev=.6); (m.tube([(3.2, 15.8, 0), (4.2, 16.4, .2)], 1.0, shade(c, .1), 8, .8) if broken else m.box(3.9, 9.6, .2, 1.7, 7.2, 2.0, c, bev=.6)); m.ball(0, 19.4, .3, 1.9, shade(c, .08), 13, 1.15); m.lathe(0, 17.6, -.3, [(2.7, 0, SF["blue"]), (2.6, 1.8, SF["blue"]), (2.2, 3.2, GOLD), (.9, 4.8, SF["blue"]), (.3, 5.8, GOLD)], 12, ry=.85); m.box(0, 16.6, 1.8, .7, 1.8, .7, shade(c, -.05), bev=.15); [m.ball(s * .7, 19.6, 1.95, .24, ("ffd04a", .7), 7) for s in (-1, 1)]; m.box(-3.9, 1.9, 2.4, .5, 14, .5, GOLD, bev=.1); m.ball(-3.9, 16.6, 2.4, .9, GOLD, 9)


@K(GS + "colossus", 5000)
def _(m, i): king(m, "f0cc8a", True); sb(m, 0, 0, 4.5, 5, -1.5, 1.9); sb(m, 0, 0, 3.2, 2.4, 0, 18)


@K(GS + "sun_throne", 2000)
def _(m, i): m.box(0, -.8, 0, 9, 1.4, 7, SAND, bev=.15); m.box(0, .6, -.4, 7, .7, 5.4, shade(SAND, .08), bev=.12); ss(m, 0, 3.6, 2.0, 1.2, 0, .6); m.box(0, 1.3, -1.0, 3.2, 1.5, 2.6, GOLD, bev=.15); m.box(0, 1.3, -2.2, 3.8, 5.0, .8, GOLD, taper=.2, bev=.15); [m.box(s * 1.9, 1.3, -.8, .6, 2.6, 2.8, SF["blue"], bev=.1) for s in (-1, 1)]; m.on(0, 8.2, -2.2, 0, 1, 90); m.lathe(0, -.3, 0, [(3.4, 0, GOLD), (3.3, .5, GOLD), (2.8, .55, ("ffd04a", .9)), (1.0, .7, ("fff0a8", .97))], 28); m.on(); [(m.on(0, 8.2, -2.2, 0, 1, 0, a), m.lathe(0, 3.4, 0, [(.34, 0, GOLD), (.02, 1.5, ("ffe08a", .7))], 4, smooth=False), m.on()) for a in range(0, 360, 24)]; [figure_at(m, s * 3.6, .6, 4.6, "f0d49a") for s in (-1, 1)]; sb(m, 0, 0, 4.5, 3.5, -.8, .6); sb(m, 0, -.4, 3.5, 2.7, 0, 1.3); sb(m, 0, -1.4, 2.2, 1.6, 0, 6)


# ---------------------------------------------------------------- Mistveil
@K(MV + "troll_mound", 700)
def _(m, i): m.lathe(0, 0, 0, [(4.4, -.8, "5a5a42"), (4.1, .6, "6a6a48"), (3.2, 2.4, "7a7a50"), (1.8, 3.9, "8a9058"), (.2, 4.6, "94a060")], 12, a0=26, a1=334, cap=False); [m.tube([(math.sin(a) * 4.0, .1, math.cos(a) * 4.0), (math.sin(a) * 2.4, 3.4, math.cos(a) * 2.4), (math.sin(a + .5) * .4, 5.3, math.cos(a + .5) * .4)], .22, "6a5a44", 6, .09) for a in np.linspace(.6, 5.7, 7)]; [m.tube([(s * 1.7, -.4, 3.8), (s * 1.6, 2.4, 3.9), (0, 3.3, 3.5)], .26, "e8dcc0", 7, .16) for s in (-1, 1)]; m.box(0, 0, 1.6, 3.4, 2.6, .3, "2a2a2c"); skull(m, 0, 3.4, 3.2, .8, eye=SM["glow"]); [m.tube([(x, .1, 4.8), (x + .8, .15, 5.2)], .08, "e8dcc0", 5) for x in (-2.4, 1.6)]; sr(m, 0, -.4, 3.8, -1, 3.6)


@K(MV + "witch_hat_hut", 1200)
def _(m, i): m.lathe(0, 0, 0, [(2.9, -.8, "5a4a44"), (2.2, .4, "6a5a50"), (1.9, 1.8, "7a6a58"), (2.1, 2.6, "7a6a58")], 11); [m.tube([(math.sin(a) * 1.9, .8, math.cos(a) * 1.9), (math.sin(a) * 3.1, -.5, math.cos(a) * 3.1)], .35, "5a4a44", 6, .12) for a in np.linspace(.4, 5.9, 7)]; m.lathe(0, 2.4, 0, [(3.0, 0, "4a4470"), (3.05, .15, "5a5488"), (1.9, .7, "5a5488")], 14); crooked_roof(m, 2.1, 6.4, 2.9, "5a5488", .28, 11, rows=9, turn=60); m.lathe(0, 2.95, 0, [(2.0, 0, "b07af0"), (1.85, .4, "b07af0")], 14, cap=False); m.door(0, .3, 2.0, 1.1, 2.0, "7a9a4a", "5a4a44"); [m.window(math.sin(math.radians(a)) * 1.95, 1.1, math.cos(math.radians(a)) * 1.95, .7, .7, "5a4a44", ("d8ff7a", .9), yaw=a, round_=True) for a in (50, -50, 140)]; sr(m, 0, 0, 2.1, -1, 5)


@K(MV + "bell_tower", 2200)
def _(m, i): m.on(0, 0, 0, 0, 1, 5, 7); w = "7f8f86"; m.box(0, -3, 0, 5.8, 14.5, 5.8, w, taper=.3, bev=.2); [m.box(sx * 2.2, 11.4, sz * 2.2, 1.0, 3.2, 1.0, w, bev=.1) for sx in (-1, 1) for sz in (-1, 1)]; m.hip(5.6, 5.6, 2.6, "5a6a60", y=14.4, over=.4, rows=4, ridge=0); m.lathe(0, 12.2, 0, [(.95, 0, "7aa08a"), (.7, .5, "7aa08a"), (.45, 1.1, "6a8a78"), (.1, 1.5, "6a8a78")], 11); [m.window(math.sin(math.radians(a)) * 2.75, 6, math.cos(math.radians(a)) * 2.75, 1.0, 2.8, "94a498", ("b8ff8a", .6), yaw=a) for a in (0, 90, 180, 270)]; m.box(0, -.4, 2.9, 2.0, 3.0, .3, "2f3a38"); m.on(); g = np.random.default_rng(5); [m.ball((-1) ** k * 2.6 + g.random() * .4, 1 + g.random() * 7, (g.random() - .5) * 5, .35 + .3 * g.random(), ["6a9a5a", "7aaa60", "5a8a58"][k % 3], 6, .8) for k in range(14)]; sb(m, 0, 0, 3.1, 3.1, -3, 14)


@K(MV + "cauldron_great", 700)
def _(m, i): m.lathe(0, 0, 0, [(.8, .4, "3a4048"), (1.6, 1.0, "4a5058"), (1.75, 2.0, "4a5058"), (1.45, 2.8, "565e66"), (1.7, 3.05, "626a74"), (1.4, 3.05, "4a5058"), (1.35, 2.85, ("9aff4a", .95)), (.4, 2.95, ("d0ff8a", .97))], 16); [m.lathe(math.sin(a) * 1.1, 0, math.cos(a) * 1.1, [(.14, -.2, "3a4048"), (.2, .9, "3a4048")], 7) for a in (0, 2.1, 4.2)]; [m.ball(math.sin(k * 2.1) * .8, 2.95, math.cos(k * 2.1) * .8, .18 + .06 * (k % 3), ("c8ff7a", .95), 7) for k in range(7)]; [m.tube([(math.sin(a) * 1.4, .05, math.cos(a) * 1.4), (math.sin(a) * .2, .5, math.cos(a) * .2)], .13, "5a4038", 5) for a in np.linspace(.3, 6, 6)]; m.ball(0, .2, 0, .8, ("7aff5a", .8), 8, .4); sr(m, 0, 0, 1.7, 0, 3)


# ---------------------------------------------------------------- Frostfang: what nobody asked for yet
@K(FF + "ice_arch", 1800)
def _(m, i): [m.crystal(s * 5.6, -1, 0, 1.6, 9.5, "9fdcf8", "f0fcff", .3, (-s * .22, .02), sides=6) for s in (-1, 1)]; [m.crystal(s * 7.4, -1, .8, 1.0, 5.4, "b8e8fc", "ffffff", .3, (s * .2, .1)) for s in (-1, 1)]; m.tube([(-4, 7.2, 0), (0, 9.2, 0), (4, 7.2, 0)], .8, "d8f2fc", 7, .8); icicles(m, -3.4, 3.4, 8.2, .2, 11, 4); [sr(m, s * 5.4, 0, 1.6, -1, 7) for s in (-1, 1)]; [sr(m, s * 7.4, .8, .9, -1, 4) for s in (-1, 1)]


# ---------------------------------------------------------------- Stormcoast
@K(SC + "pirate_tower", 1800)
def _(m, i): m.lathe(0, 0, 0, [(2.5, -1, "6a4a40"), (2.6, 0, "8a6250"), (3.1, 3.2, "a87a60"), (2.9, 6, "a87a60"), (2.4, 8.4, "8a6250")], 16); [m.lathe(0, y, 0, [(r, 0, IRON), (r + .1, .12, IRON), (r, .5, IRON)], 16, cap=False) for y, r in ((.5, 2.75), (3.0, 3.1), (5.8, 2.92), (7.8, 2.55))]; m.lathe(0, 8.4, 0, [(3.2, -.2, "6a4a40"), (3.3, 0, "9a7058"), (.2, .02, "b08a68")], 16); [m.box(math.sin(a) * 3.1, 8.4, math.cos(a) * 3.1, .14, 1.0, .14, "6a4a40", bev=.02) for a in np.linspace(0, 6.28, 13)[:-1]]; posts(m, (-1.7, 1.7), (-1.7, 1.7), 2.6, "6a4a40", .11, 8.4); m.spike(0, 10.8, 0, 2.7, 2.4, "b84a3a", 12, .3, 5); wheel(m, 0, 4.4, 3.05, 1.0, "e0b060", 90, .16); m.door(0, 0, 2.72, 1.2, 2.2, "4a3a3a", "5a4038"); m.cloth(lambda u, v: (v * 2.0, 14.6 - u * 1.2, .1 * math.sin(v * 6)), 3, 6, "2f2a3a"); m.lathe(0, 13, 0, [(.06, 0, "6a4a40"), (.05, 1.8, "6a4a40")], 5); [lantern(m, s * 2.2, 10.4, 2.2, ("ff9a4a", .95), 1.2) for s in (-1, 1)]; sr(m, 0, 0, 3.0, -1, 8.4)


@K(SC + "wreck_ribs", 1200)
def _(m, i): [m.tube([(s * .4, -.6, z), (s * 3.2, .8, z), (s * 4.2, 3.4, z), (s * 3.9, 6.6 - abs(z) * .22 - .9 * (k % 3 == 1), z + .3)], .3, "7a6a68", 6, .13) for k, z in enumerate(np.linspace(-7.6, 7.6, 8)) for s in (-1, 1)]; m.tube([(0, -.5, -9), (0, -.5, 6), (0, 1.6, 9), (0, 5, 10.4)], .4, "6a5a58", 7, .2); [m.box(s * 3.9, 1.4 + .8 * q, -2.6 + 3 * (q % 2), .14, .55, 7, "8a7a74", bev=.03) for s in (-1, 1) for q in range(3)]; m.lathe(-1.4, -.6, -2, [(.32, 0, "7a6458"), (.2, 7, "8a7468")], 8, lean=(.3, .1)); [sb(m, s * 3.9, 0, .4, 7.8, -1, 5) for s in (-1, 1)]


@K(SC + "siren_shell", 700)
def _(m, i):
    for up in (0, 1):
        for k in range(9): a = math.radians(-64 + k * 16); L = 3.9 * (1 - .1 * abs(k - 4) / 4); d = [(0, .5 if not up else .7, -1.4), (math.sin(a) * L * .5, .1 if not up else 2.6, -1.4 + math.cos(a) * L * (.45 if not up else .12)), (math.sin(a) * L * .82, .5 if not up else 4.7, -1.4 + math.cos(a) * L * (.82 if not up else .05))]; m.tube(d, .3, ["ffc8d8", "f8a8c8"][k % 2] if not up else ["fff0f0", "ffc8d8"][k % 2], 6, .46)
    m.ball(0, 1.3, .3, .72, ("f0f8ff", .9), 14, low=("d8c8ff", .8)); sr(m, 0, -.2, 2.2, -.5, 1.2); sb(m, 0, -1.3, 2.6, .6, 0, 4.6)


@K(SC + "sea_arch", 3000)
def _(m, i): c = "5a7a78"; rocks(m, [(8.4, 0, 7, 12), (-8.6, .4, 7.4, 13), (10.4, 1, 4.6, 6), (-10.6, -1.4, 4.6, 7)], c, "8ab890", 21); rocks(m, [(6, 0, 8, 6.4, 9.6), (-6, .2, 8, 6.4, 10), (0, 0, 11, 5, 12.8)], c, "8ab890", 28, False); g = np.random.default_rng(8); [m.lathe((-1) ** k * (5.2 + g.random()), g.random() * 2.5, (g.random() - .5) * 5, [(.25, 0, "e8e0d8"), (.1, .28, "c8c0c0")], 6) for k in range(16)]


@K(SC + "maw_gate", 3500)
def _(m, i):
    c = "3f7a84"; b = "e8f0e4"
    for s in (-1, 1): m.tube([(s * 13, -2, 4), (s * 12, 5, 2), (s * 9.6, 11, 0), (s * 5, 15, -1), (0, 16.4, -1.4)], 2.4, c, 10, 2.0); m.tube([(s * 13.4, -2, 1), (s * 10, 1.2, 5), (s * 7.4, 1.0, 9)], 1.5, c, 9, .9); [m.lathe(s * x, y, z, [(.62, 0, b), (.45, -L * .5, b), (.03, -L, "ffffff")], 7) for x, y, z, L in ((2.2, 14.6, .2, 4.2), (5.0, 13.6, .6, 5.0), (7.8, 11.4, 1.2, 3.8), (9.8, 8.6, 2, 2.6))]; [m.lathe(s * x, y, z, [(.55, 0, b), (.03, L, "ffffff")], 7) for x, y, z, L in ((12.2, 1.0, 3.6, 2.8), (10.4, 1.8, 5, 3.4), (8.6, 1.6, 7.4, 2.6))]; m.ball(s * 6.4, 17.0, 0, 1.5, c, 10); m.ball(s * 6.6, 17.2, 1.0, .8, ("5ff8d8", .97), 9); [m.lathe(s * (4 + 2.6 * k), 17.2 - k * 1.3, -2 - k * .5, [(.9, 0, shade(c, .15)), (.05, 4 - k * .6, ("7fe8d8", .4))], 5, smooth=False, lean=(s * .3, -.4)) for k in range(4)]; sr(m, s * 12, 2.4, 3.2, -2, 9); sr(m, s * 8.6, 7.2, 1.6, -1, 3)
    m.ball(0, 17.6, 1.4, 1.7, c, 10, .6, sz=1.6)


# ---------------------------------------------------------------- Evernight
@K(EN + "dragon_skull", 1500)
def _(m, i): c = "cfc8e4"; m.ball(0, 2.6, -2.2, 2.7, c, 13, .85, sz=1.1); m.box(0, .8, 2.0, 3.0, 2.2, 5.4, c, taper=.6, bev=.6); m.box(0, -.4, 1.8, 2.6, .8, 5.6, shade(c, -.1), bev=.3); [m.ball(s * 1.5, 3.0, -.4, .75, ("b86aff", .97), 9) for s in (-1, 1)]; [m.tube([(s * 1.7, 4.2, -2.6), (s * 3.0, 5.4, -4), (s * 3.4, 6.2, -6.2)], .5, shade(c, -.15), 8, .06) for s in (-1, 1)]; [m.lathe(s * 1.25, .85, .2 + k * .75, [(.2, 0, "f4f0ff"), (.02, -1.0, "ffffff")], 5) for s in (-1, 1) for k in range(6)]; sb(m, 0, 1.4, 1.6, 3.4, -.5, 2.6); sr(m, 0, -2.2, 2.5, -.5, 4.6)


@K(EN + "great_sword", 2500)
def _(m, i): m.on(0, -1, 0, 0, 1, 4, 9); m.box(0, 0, 0, 1.5, 8.6, .3, "9a98c8", bev=.12); m.box(0, .4, .17, .24, 8, .06, ("b86aff", .9), bev=.01); m.box(0, 8.4, 0, 4.4, .6, .8, "5a588a", bev=.2); [m.ball(s * 2.3, 8.7, 0, .45, "5a588a", 8) for s in (-1, 1)]; m.lathe(0, 9, 0, [(.28, 0, "3a3560"), (.24, 3.4, "3a3560")], 8); m.ball(0, 12.9, 0, .6, ("b86aff", .8), 10); m.on(); rocks(m, [(.9, .6, 1.4, 1.0), (-.8, -.5, 1.5, .9), (-.6, .9, 1.0, .7)], "4a4680", None, 3); sr(m, 0, 0, 1.0, -1, 8)


@K(EN + "moon_gate", 3000)
def _(m, i):
    for k in range(26): a = math.radians(-152 + k * 12.16); m.box(math.sin(a) * 6.6, 8 + math.cos(a) * 6.6 - .8, 0, 1.6, 1.6, 2.2, shade("3a3866", .08 * math.sin(k * 2)), bev=.12) if k % 5 != 2 else m.box(math.sin(a) * 6.6, 8 + math.cos(a) * 6.6 - .7, 0, 1.4, 1.4, 1.9, ("c8c0ff", .9), bev=.12)
    [m.box(s * 5.6, -1.5, 0, 3.4, 3.6, 3.2, "33305c", bev=.2) for s in (-1, 1)]; [sb(m, s * 6.0, 0, 1.7, 1.5, -1, 10) for s in (-1, 1)]; m.crystal(0, 14.8, 0, .6, 2.4, "b8a8ff", "ffffff", .95)


@K(EN + "armillary", 2500)
def _(m, i):
    m.ball(0, 0, 0, 1.3, ("f0d8ff", .98), 14)
    for r, p, q in ((5.6, 90, 0), (5.0, 20, 25), (4.4, -35, -20), (3.6, 60, 40)): m.on(0, 0, 0, 0, 1, p, q); m.lathe(0, -.14, 0, [(r, 0, "a8a8d0"), (r + .3, .14, "d8d8f4"), (r, .28, "a8a8d0"), (r - .3, .14, "8a88b8"), (r, 0, "a8a8d0")], 48, cap=False); [m.ball(math.sin(a) * r, 0, math.cos(a) * r, .22, ("c8a8ff", .95), 6) for a in np.linspace(0, 6.28, 7)[:-1]]; m.on()


@K(EN + "safe_light", 700)
def _(m, i): m.lathe(0, 0, 0, [(.8, -.6, "4a5080"), (.8, .2, "5a6090"), (.4, .4, "6a70a0"), (.3, 2.2, "7a80b0"), (.6, 2.5, "b9c4d8")], sides=6); m.crystal(0, 2.5, 0, .3, 1.2, "7ff0f0", "ffffff", .98); sr(m, 0, 0, .6, -.5, 3)


@K("props/wonder_harp", 700)
def _(m, i): m.tube([(-1.4, -.4, 0), (-1.7, 2.4, 0), (-.6, 4.2, 0), (1.3, 3.6, 0)], .22, "e8dcc0", 8, .1); m.tube([(1.3, 3.6, 0), (1.0, 1.6, 0), (-1.2, .1, 0)], .16, "e8dcc0", 7); [m.tube([(-1.5 + .32 * k, 2.6 + .24 * k - .04 * k * k, 0), (-1.0 + .3 * k, .3 + .22 * k, 0)], .02, ("bff8ff", .9), 3) for k in range(7)]; sr(m, 0, 0, 1.0, 0, 3)


# ---------------------------------------------------------------- nature, only what places use
ROCKC = {"sunblossom": ("b8aeb4", "9ac05a"), "moonwhisper": ("7a7498", "5fa8a0"), "dragonspine": ("9a88b8", "b8c890"), "crownlands": ("c8bcc4", "a0c878"), "goldsands": ("dc9058", "f4bc7a"), "mistveil": ("6f7f72", "7a9a5a"), "frostfang": ("8a9cc0", "f0f8ff"), "stormcoast": ("5f7f7c", "8ab890"), "evernight": ("4a4680", "6a58b8")}


@K(["nature/%s/rock_%s" % (z, q) for z in ROCKC for q in "abc"] + ["nature/%s/boulder_a" % z for z in ROCKC] + ["nature/dragonspine/rock_d"], 420)
def _(m, i):
    z = i.split("/")[1]; c, t = ROCKC[z]; big = "boulder" in i; s = sum(map(ord, i)) % 97; w = 3.2 if big else [1.3, 1.7, 1.0, 1.4][V(i)]; m.rock(0, -.35 * w, 0, w * 1.15, w * (1.05 if big else .95), w, c, top=t, seed=s); (m.rock(w * .55, -.3, w * .3, w * .55, w * .5, w * .5, shade(c, .08), top=t, seed=s + 1) if V(i) != 2 or big else 0); sr(m, 0, 0, w * .5, -1, w * .62)


LEAF = {"nature/sunblossom/oak": (11, .55, "8a6248", ["6fb544", "86c452", "5aa040"]), "nature/sunblossom/blossom": (7, .28, "8a6258", ["f8a8c8", "ffc4da", "f58ab8"]), "nature/sunblossom/appletree": (5, .24, "8a6248", ["7fbf4a", "95cc58", "e8584a"]), "nature/crownlands/blossom": (8, .3, "8a6a68", ["f8b0d0", "ffd0e2", "f090c0"]), "nature/crownlands/plane": (13, .5, "b0a088", ["7fbf5a", "98cc68", "68ac50"]),
        "nature/moonwhisper/elder": (20, 1.4, "5f4a7a", ["2f9a94", "3fb0a4", "3a82a0"]), "nature/moonwhisper/moontree": (11, .4, "7a6a98", ["4fd0c0", "6fe0d0", "5ab8d8"]), "nature/evernight/moonwood": (11, .38, "4a4080", ["5a7af0", "6a9aff", "8a6af0"]), "nature/stormcoast/windpine": (8, .3, "7a6460", ["4a9078", "5aa088", "3f8070"]), "nature/mistveil/willow": (12, .5, "6a5f50", ["7a9a58", "8aa860", "6a8a54"])}


@K([k + "_" + q for k in LEAF for q in "abc" if not (("appletree" in k or "plane" in k) and q == "c")], 700)
def _(m, i):
    h, r, bark, cols = LEAF[i[:-2]]; k = V(i); h *= [1, .86, 1.12][k]; tree(m, r, h, bark, cols, 1.25 if h < 14 else 1.0, sum(map(ord, i)) % 50, limbs=5, low=.42 if h < 14 else .6, glow=.35 if "moon" in i and "elder" not in i else 0., roots=4 if h < 14 else 7, lean=.05 * (k - 1)); sr(m, 0, 0, r * 1.2, -1, h * .5)
    if "willow" in i: g = np.random.default_rng(k); [m.tube([(math.sin(a) * R, h * .82, math.cos(a) * R), (math.sin(a) * (R + .7), h * .5, math.cos(a) * (R + .7)), (math.sin(a) * (R + .5), h * (.12 + .2 * g.random()), math.cos(a) * (R + .5))], .16, cols[q % 3], 4, .05) for q, a in enumerate(np.linspace(0, 6.28, 26)[:-1]) for R in (h * .22 + g.random() * h * .12,)]


CONE = {"nature/crownlands/cypress": (11, 1.0, ["4f9a68", "5aa870"], 0), "nature/dragonspine/pine": (13, 2.9, ["3f8a62", "4f9a6c"], 0), "nature/frostfang/fir": (13, 2.8, ["4a7a90", "5a8aa0"], 1), "nature/dragonspine/snowpine": (13, 2.7, ["4a8a78", "5a9a86"], 1)}


@K([k + "_" + q for k in CONE for q in "abc" if not (("cypress" in k or "snowpine" in k) and q == "c")], 700)
def _(m, i):
    h, r, cols, snow = CONE[i[:-2]]; h *= [1, .84, 1.16][V(i)]; m.lathe(0, 0, 0, [(.42, -.8, "6a5058"), (.3, h * .2, "7a6058")], 8); sr(m, 0, 0, .4, -1, h * .5)
    if r <= 1: m.lathe(0, .6, 0, [(.35, 0, cols[0]), (r, h * .18, cols[0]), (r * .95, h * .45, cols[1]), (r * .5, h * .78, cols[1]), (.02, h - .6, shade(cols[1], .2))], 11); return
    n = 6
    for k in range(n): t = k / n; R = r * (1 - t * .82); y = h * (.14 + .80 * t); q = cols[k % 2]; m.lathe(0, y, 0, [(R * .55, -.03 * h, shade(q, -.3)), (R, -.045 * h, q), (R * .55, h * .08, shade(q, .1) if not snow else "eaf4fc"), (.05, h * .2, shade(q, .15) if not snow else "f8fcff")], 11, twist=k * 17)


@K(["nature/goldsands/palm_%s" % q for q in "abc"], 700)
def _(m, i):
    h = [10, 8.4, 11.6][V(i)]; b = [1.4, -1.6, .8][V(i)]; m.tube([(0, -.8, 0), (b * .2, h * .3, 0), (b * .6, h * .65, .1), (b, h, .2)], .34, "a8805a", 8, .2); sr(m, 0, 0, .4, -1, h * .6)
    for k in range(11):
        a = k * .5712; L = 3.4 + .5 * math.sin(k * 2); up = .8 * (k % 2); P = [(b + math.sin(a) * L * t, h + .1 + up * t + 1.0 * t - 2.6 * t * t, .2 + math.cos(a) * L * t) for t in (0, .3, .6, 1.0)]
        for (p, w), (q, w2) in zip(zip(P, (.1, .5, .45)), zip(P[1:], (.5, .45, .03))): s, c = math.cos(a), -math.sin(a); m.raw([(p[0] - s * w, p[1] - .15, p[2] - c * w), p, (p[0] + s * w, p[1] - .15, p[2] + c * w), (q[0] - s * w2, q[1] - .15, q[2] - c * w2), q, (q[0] + s * w2, q[1] - .15, q[2] + c * w2)], [(0, 3, 1), (1, 3, 4), (1, 4, 2), (2, 4, 5), (0, 1, 3), (1, 4, 3), (1, 2, 4), (2, 5, 4)], ["5aa848", "74bc52"][k % 2])
    [m.ball(b + math.sin(a) * .3, h - .15, .2 + math.cos(a) * .3, .2, "c87a3a", 6) for a in (0, 2, 4)]


@K("nature/crownlands/hedge_a", 170)
def _(m, i): m.box(0, -.2, 0, 2.8, 1.2, .62, "467f48", taper=.05, bev=.16); g = np.random.default_rng(6); [m.crown(-1.24 + .31 * k, .32 + .48 * q, 0, .42, ["5a9e58", "68ac5e"][(k + q) % 2], g, 16, .8, core=False, leaf=.17) for k in range(9) for q in (0, 1)]; sb(m, 0, 0, 1.5, .4, -.2, 1.1)


@K("nature/crownlands/topiary_a", 170)
def _(m, i): m.box(0, -.2, 0, .8, .7, .8, "e6dade", bev=.06); m.lathe(0, .5, 0, [(.08, 0, "7a6058"), (.08, .4, "7a6058")], 6); g = np.random.default_rng(8); m.crown(0, 1.2, 0, .55, "5a9e58", g, 64, 1., leaf=.15); m.crown(0, 1.95, 0, .37, "68ac5e", g, 40, 1., leaf=.12); m.crown(0, 2.4, 0, .17, "74b868", g, 16, 1., leaf=.08); sr(m, 0, 0, .5, 0, 2.2)


@K(["nature/crownlands/rosebush_a", "nature/crownlands/rosebush_b", "nature/sunblossom/flowerbush_a", "nature/sunblossom/flowerbush_b", "nature/sunblossom/bush_a", "nature/sunblossom/bush_b"], 170)
def _(m, i):
    g = np.random.default_rng(sum(map(ord, i))); c = {"rosebush_a": ["f06a9a", "ff9ac0"], "rosebush_b": ["fff0f4", "ffd0e0"], "flowerbush_a": ["b58af0", "d0b0ff"], "flowerbush_b": ["ffd75a", "fff0b0"]}.get(i.split("/")[-1]); [m.ball((g.random() - .5) * .9, .3 + g.random() * .5, (g.random() - .5) * .9, .38 + g.random() * .15, ["5a9e50", "6fb35a", "4f9048"][k % 3], 7, .85) for k in range(7)]
    if c: [m.ball(math.sin(a) * r, .55 + .65 * (1 - r), math.cos(a) * r, .1, c[k % 2], 5) for k, (a, r) in enumerate((g.random() * 6.28, .3 + .55 * g.random()) for _ in range(20))]


@K(["nature/crownlands/flowerbed_a", "nature/crownlands/flowerbed_b"], 170)
def _(m, i): g = np.random.default_rng(V(i)); c = [["f7a0c8", "fff0f6", "c8a0f8"], ["ffd75a", "ff9a7a", "fff6e8"]][V(i)]; m.ball(0, -.05, 0, 1.0, "5a9e50", 12, .18); [m.ball(math.sin(a) * r, .2 + .12 * g.random(), math.cos(a) * r, .1 + .04 * g.random(), c[k % 3], 5) for k, (a, r) in enumerate((g.random() * 6.28, g.random() ** .5 * .95) for _ in range(44))]


@K(["nature/crownlands/lily_a", "nature/moonwhisper/lily_a"], 100)
def _(m, i): gl = "moon" in i; [m.lathe(x, .02, z, [(r, 0, "4f9a68"), (r, .03, "68b47a"), (.02, .035, "7ac488")], 9, a0=20 + k * 60, a1=350 + k * 60) for k, (x, z, r) in enumerate(((0, 0, .5), (.8, .3, .35), (-.5, .7, .3)))]; [m.lathe(.05, .05, 0, [(.02, 0, ("ffd0e8", .4 if gl else 0)), (.22 - .06 * k, .14 + .05 * k, ("fff0f8", .8 if gl else .1))], 7 - k, cap=False) for k in range(2)]


@K(["nature/moonwhisper/glowcap_%s" % q for q in "abc"], 520)
def _(m, i): k = V(i); h = [2.5, 4.2, 6.0][k]; c, gl = [("f58ac8", ("ffc8ec", .9)), ("38b8c8", ("a8f8f0", .9)), ("8a6af0", ("d8c0ff", .9))][k]; m.lathe(0, 0, 0, [(h * .11, -.5, "c8b8dc"), (h * .075, h * .3, "e4d8f0"), (h * .06, h * .8, "f0e6f8")], 9, lean=(.04, 0)); capp(m, h * .04 * h * .2, h * .78, 0, h * .42, h * .3, c, 9, gl, 16, k); sr(m, 0, 0, h * .1, -.5, h)


@K(["nature/moonwhisper/moonflower_a", "nature/moonwhisper/glowfern_a", "nature/evernight/nightrose_a", "nature/evernight/glowbush_a"], 110)
def _(m, i):
    g = np.random.default_rng(3); c, gl = {"moonflower_a": ("4f9a8a", "bfe8ff"), "glowfern_a": ("3fa89a", "7ff0e0"), "nightrose_a": ("4a4a8a", "c86af8"), "glowbush_a": ("4a4488", "9a8aff")}[i.split("/")[-1]]
    for k in range(9): a = g.random() * 6.28; r = .2 + .3 * g.random(); h = .35 + .35 * g.random(); m.tube([(0, 0, 0), (math.sin(a) * r * .6, h * .8, math.cos(a) * r * .6), (math.sin(a) * r * 1.3, h, math.cos(a) * r * 1.3)], .035, c, 4, .015); m.ball(math.sin(a) * r * 1.3, h, math.cos(a) * r * 1.3, .07, (gl, .9), 5)


@K(["nature/moonwhisper/root_a", "nature/moonwhisper/root_b"], 700)
def _(m, i): s = 1 if V(i) == 0 else -1; m.tube([(-3.8, -1, 0), (-3.0, 1.4, .3 * s), (-1, 3.2, .5 * s), (1.4, 3.1, 0), (3.1, 1.3, -.4 * s), (3.9, -1, 0)], .7, "5f4a7a", 9, .5); m.tube([(-3.4, -.6, .9), (-1.6, 2.2, .9), (.6, 3.4, .3)], .3, "6a558a", 7, .1); [capp(m, x, 3.3 - abs(x) * .4, .3, .35, .25, "3fd0c8", 3, ("a8fff0", .9), 9) for x in (-1.6, .2, 1.5)]; [sr(m, q * 3.4, 0, .8, -1, 1.6) for q in (-1, 1)]


CRY = {"nature/moonwhisper/crystal": ("5fe0e0", "8a9af8"), "nature/dragonspine/crystal": ("f06ad0", "6ab8f8"), "nature/frostfang/iceshard": ("9fdcf8", "c8ecff"), "nature/evernight/shard": ("a85af8", "7a6af8")}


@K([k + "_" + q for k in CRY for q in ("ab" if "moonw" in k else "abcd" if "evern" not in k else "abc")] + ["nature/dragonspine/crystal_giant_a", "nature/dragonspine/crystal_giant_b"], 700)
def _(m, i):
    k = V(i); q = CRY[[z for z in CRY if i.startswith(z)][0]]; c = q[k % 2]; h = {"moonwhisper": [1.2, 2.2], "dragonspine": [2, 2.8, 3.4, 4.0], "frostfang": [1.2, 2.2, 3.2, 4.2], "evernight": [2.2, 4.4, 7.0]}[i.split("/")[1]][k] if "giant" not in i else [10, 13][k]; gl = .35 if "frost" in i else .8
    m.crystal(0, -.3, 0, h * .14, h, c, "ffffff", gl, (.06, .03)); [m.crystal(math.sin(a) * h * .14, -.3, math.cos(a) * h * .14, h * .08, h * t, shade(c, .1), "ffffff", gl, (math.sin(a) * .3, math.cos(a) * .3)) for a, t in ((.6, .55), (2.2, .42), (3.9, .6), (5.2, .36))]; sr(m, 0, 0, h * .2, -1, h * .6)


COL = {"goldsands": ("ecca8c", GOLD), "mistveil": ("7f8f86", "94a498"), "evernight": ("54548c", "9a98d4")}


@K(["nature/%s/ruin_column_%s" % (z, q) for z in COL for q in ("abc" if z != "mistveil" else "a")], 700)
def _(m, i): c, t = COL[i.split("/")[1]]; h = [6.6, 4.4, 2.2][V(i)]; m.box(0, -1, 0, 1.6, 1.4, 1.6, shade(c, -.08), bev=.08); m.lathe(0, .4, 0, [(.6, 0, c), (.5, .25, c), (.45, h - .6, shade(c, .06))], 12); (m.box(0, h - .3, 0, 1.4, .5, 1.4, t, bev=.08) if V(i) == 0 else m.rock(.05, h - .8, 0, .9, .6, .85, c, seed=V(i), seg=8)); sr(m, 0, 0, .65, -1, h)


@K(["nature/%s/ruin_wall_%s" % (z, q) for z in ("goldsands", "evernight") for q in "ab"], 420)
def _(m, i): c, t = COL[i.split("/")[1]]; [m.box(-2 + k * 1.02, -1, 0, 1.04, 1 + h, .9, shade(c, .06 * (k % 2)), bev=.08) for k, h in enumerate([(3.6, 3.0, 1.6, 2.2, .9), (1.2, 2.4, 3.4, 3.2, 1.9)][V(i)])]; m.box(0, .3, .46, 5, .2, .1, t, bev=.03); sb(m, 0, 0, 2.6, .5, -1, 2)


@K(["nature/%s/ruin_arch_a" % z for z in ("mistveil", "evernight")], 700)
def _(m, i): c, t = COL[i.split("/")[1]]; h = 5.2 if "mist" in i else 7; m.arch(h, h, 1.2, h * .6, h * .78, c, point=.5, trim=t, foot=1, seg=10); [sb(m, s * h * .4, 0, h * .1, .65, -1, h) for s in (-1, 1)]


@K(["nature/%s/grave_%s" % (z, q) for z in ("mistveil", "evernight") for q in "ab"], 200)
def _(m, i): c = "8a9a90" if "mist" in i else "6a68a0"; m.on(0, 0, 0, 0, 1, -5, 4 - 8 * V(i)); m.box(0, -.4, 0, .8, 1.35, .22, c, bev=.08); (m.lathe(0, .95, 0, [], 3) if 0 else m.box(0, .9, 0, .3, .55, .2, c, bev=.05) if V(i) else m.ball(0, .95, 0, .4, c, 9, .6, sz=.27)); m.on(); m.ball(0, -.05, .9, .7, "6a8a58" if "mist" in i else "5a50a0", 8, .25, sz=1.4); sb(m, 0, 0, .4, .15, 0, 1.1)


@K(["nature/mistveil/deadtree_a", "nature/evernight/deadtree_a", "nature/frostfang/deadfir_a"], 520)
def _(m, i): c = {"m": "6a6058", "e": "4a4470", "f": "7a7a90"}[i.split("/")[1][0]]; m.tube([(0, -.8, 0), (.2, 2, 0), (-.1, 4.4, .2), (.4, 6.8, .1)], .42, c, 8, .08); [m.tube([(0, y, 0), (math.sin(a) * L * .6, y + L * .4, math.cos(a) * L * .6), (math.sin(a + .3) * L, y + L * .9, math.cos(a + .3) * L)], .16, c, 5, .03) for y, a, L in ((2.4, .5, 2.4), (3.4, 2.6, 2.6), (4.4, 4.4, 2.0), (5.2, 1.4, 1.4))]; sr(m, 0, 0, .45, -1, 5)


@K(["nature/evernight/floating_rock_%s" % q for q in "abc"], 1500)
def _(m, i): r = [1.5, 2.6, 4.0][V(i)]; m.rock(0, -r * .9, 0, r * 2, r * 1.8, r * 1.8, "4a4680", top="6f60c8", seed=V(i) + 40); m.crystal(0, -r * .6, 0, r * .22, -r * 1.1, "a85af8", "e8c8ff", .9)


@K(["nature/evernight/thorn_a", "nature/evernight/thorn_b"], 260)
def _(m, i): [m.tube([(math.sin(a) * .3, -.4, math.cos(a) * .3), (math.sin(a) * 1.1, 1.1, math.cos(a) * 1.1), (math.sin(a + .5) * 1.0, 2.2 - .2 * k, math.cos(a + .5) * 1.0), (math.sin(a + 1.1) * .3, 2.8 - .2 * k, math.cos(a + 1.1) * .3)], .13, ["4a3a6a", "5a4480"][k % 2], 5, .02) for k, a in enumerate((0, 1.3, 2.6, 3.9, 5.1))]; sr(m, 0, 0, .9, -.4, 2)


@K(["nature/frostfang/snowdrift_a", "nature/frostfang/snowdrift_b"], 300)
def _(m, i): m.ball(0, -.2, 0, 2.0, "f0f7ff", 12, .42, sz=.7); m.ball([1.2, -1.1][V(i)], -.2, .3, 1.2, "e4f0fc", 10, .4)


@K(["nature/stormcoast/shell_a", "nature/stormcoast/shell_b"], 160)
def _(m, i): s = [.5, 1.3][V(i)]; m.lathe(0, s * .32, 0, [(s * .36, -s * .3, "ffd8d0"), (s * .4, 0, "fff0e4"), (s * .22, s * .35, "f8b8b0"), (s * .1, s * .6, "fff0e4"), (.01, s * .8, "f8b8b0")], 9, twist=140)


@K(["nature/stormcoast/driftwood_a", "nature/stormcoast/driftwood_b"], 200)
def _(m, i): m.tube([(-1.6, .1, 0), (-.3, .25, .2), (1.4, .12, -.1)], .17, "b8a898", 6, .08); m.tube([(-.2, .25, .2), (.4, .8, .6)], .08, "b8a898", 5, .03)


@K(["nature/stormcoast/coral_%s" % q for q in "abc"], 200)
def _(m, i): c = ["ff8a7a", "ffb040", "e07af0"][V(i)]; h = [.7, 1.3, 1.9][V(i)]; [m.tube([(0, -.1, 0), (math.sin(a) * h * .25, h * .45, math.cos(a) * h * .25), (math.sin(a + .4) * h * .42, h * t, math.cos(a + .4) * h * .42)], h * .1, (c, .25), 6, h * .06) for a, t in ((0, 1.0), (1.2, .8), (2.5, .95), (3.8, .7), (5.0, .9))]


@K(["nature/goldsands/skull_a", "nature/frostfang/bones_a", "nature/dragonspine/bones_a"], 420)
def _(m, i): skull(m, 0, -.1, 0, 2.4 if "gold" in i else 1.2, eye=("4a3a3a", 0.), horns=1.); sr(m, 0, .2, 1.0 if "gold" in i else .5, -.2, 1.6)


@K("nature/goldsands/ribs_a", 700)
def _(m, i): [m.tube([(s * .4, -.4, z), (s * 2.0, 1.4, z), (s * 1.7, 3.4, z), (s * .5, 4.6 - abs(z) * .3, z)], .2, "f0e6d2", 6, .07) for z in np.linspace(-3, 3, 5) for s in (-1, 1)]; [sr(m, s * 1.9, z, .3, 0, 3) for z in np.linspace(-3, 3, 5) for s in (-1, 1)]


@K(["nature/goldsands/cactus_a", "nature/goldsands/cactus_b"], 300)
def _(m, i): h = [2.6, 4.0][V(i)]; m.lathe(0, 0, 0, [(.3, -.3, "5a9a58"), (.34, h * .6, "6fb068"), (.28, h * .94, "7abc70"), (.05, h, "8ac87c")], 9); [m.tube([(0, h * y, 0), (s * .8, h * y + .1, 0), (s * .85, h * (y + .3), 0)], .2, "6fb068", 7, .16) for s, y in ((-1, .35), (1, .48))]; m.ball(0, h, 0, .16, "ff7ab0", 6, .7); sr(m, 0, 0, .4, 0, h)


@K("nature/goldsands/papyrus_a", 130)
def _(m, i): g = np.random.default_rng(1); [(m.tube([(x, -.3, z), (x * 1.5, h, z * 1.5)], .03, "7ab060", 4), m.ball(x * 1.5, h, z * 1.5, .2, "a8cc70", 6, .6)) for x, z, h in ((g.random() - .5, g.random() - .5, 1.4 + .8 * g.random()) for _ in range(9))]


@K(["nature/mistveil/reeds_a", "nature/sunblossom/reeds_a", "nature/mistveil/cattail_a"], 140)
def _(m, i): g = np.random.default_rng(2); [m.tube([(x, -.3, z), (x * 1.2, h * .6, z * 1.2), (x * 1.7, h, z * 1.7)], .035, ["8aa05a", "9ab068"][k % 2], 3, .008) for k, (x, z, h) in enumerate((g.random() - .5, g.random() - .5, 1.1 + .9 * g.random()) for _ in range(16))]; [m.lathe(x, h, .1, [(.05, 0, "7a5038"), (.05, .3, "7a5038"), (.01, .4, "7a5038")], 5) for x, h in ((.2, 1.4), (-.3, 1.2))]


@K("nature/sunblossom/sunflower_a", 170)
def _(m, i): m.tube([(0, -.2, 0), (.05, 1.0, 0), (0, 1.7, .1)], .04, "6fae44", 5); m.on(0, 1.75, .15, 0, 1, 70); m.lathe(0, 0, 0, [(.32, 0, "ffc82e"), (.14, .05, "ffd75a")], 11, smooth=False); m.ball(0, .04, 0, .14, "7a4a2a", 7, .4); m.on(); [m.ball(s * .2, .8 + .2 * s, 0, .16, "6fae44", 5, .3) for s in (-1, 1)]


@K(["nature/sunblossom/standing_stone_%s" % q for q in "abc"], 420)
def _(m, i): h = [3.6, 2.8, 4.2][V(i)]; m.on(0, 0, 0, 0, 1, 3 * V(i) - 3, 4 - 3 * V(i)); m.rock(0, -.8, 0, 1.6, h + .8, 1.0, "b4aab8", top="9ac05a", seed=V(i) + 60, seg=7); m.box(0, h * .5, .42, .16, .7, .1, ("5ff0e4", .8), bev=.02); m.on(); sr(m, 0, 0, .75, -1, h)
