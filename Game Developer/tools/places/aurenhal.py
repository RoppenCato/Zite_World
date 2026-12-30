"""Aurenhal, the great city. Read lay.py, bits.py and flat.py (the hill) first. Owner: Chuck.      python tools/places/aurenhal.py
Angles: 0 east, 90 south, 180 west, 270 north. From the middle outwards: the Zite Plaza (65, under the crystal), the third terrace (61: Crown Hall, the mages' tower, the temple, great houses),
the second (53: the warriors' hall and its yard in the west, the inn and its garden in the south, library, tailor, apothecary), the outer town (45: in the south, by the gate, the market with all one needs every day, waystone, board, smiths, apothecary, tailor, stables;  blossom gardens in the north, smiths in the east, harbour stairs south-east).
The main way: south gate, market, up the slope in the south-west, past the warriors, up the second slope in the north, down upon the plaza from behind. The stairs from the market go straight up under the Zite."""
from bits import *
from squares import Square, STORIES
from stalls import stalls, loom
import flat
from flat import r2, r3, r4, rw, T1, T2, T3, TOP

A = "town/aurenhal/"; CL = "nature/crownlands/"
L = Lay("aurenhal", 0, 0, 214, seed=11, home=(0, 180), roads_=False); g = L.g
P = lambda r, f: polar(0, 0, r, f)
out = lambda f: 90 - f      # the yaw of what looks outwards at that angle
arc = lambda f0, f1, r, n=None: [P(r(f) if callable(r) else r, f) for f in np.linspace(f0, f1, n or max(2, int(abs(f1 - f0) / 3) + 1))]
ramp = {q["id"]: q for q in flat.RAMPS}; pretty = lambda k: ["house_a", "house_b", "house_c", "house_d", "house_e", "house_f", "house_narrow"][k % 7]


def ring(m, r, step, Y, gaps=(), skip=None, turn=0., f0=0., **more):
    """Pieces round the hill along a line r(f), each about as long as step; gaps: [(angle, metres left open to each side)], cut exactly."""
    G = sorted((c % 360, math.degrees(w / r(c))) for c, w in gaps) or [(f0, 0.)]
    for (c, w), (d, v) in zip(G, G[1:] + [(G[0][0] + 360, G[0][1])]):
        a0, a1 = c + w, d - v; fine = np.linspace(a0, a1, max(8, int((a1 - a0) * 12))); xy = np.array([P(r(f), f) for f in fine]); D = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(xy, axis=0).T))]); n = max(1, round(D[-1] / step)); at = [np.interp(D[-1] * k / n, D, fine) for k in range(n + 1)]
        for a, b in zip(at, at[1:]):
            if skip and skip((a + b) / 2 % 360): continue
            p, q = np.array(P(r(a), a)), np.array(P(r(b), b)); m_ = (p + q) / 2; l = float(np.hypot(*(q - p))); y = Y((a + b) / 2) if callable(Y) else Y
            L.put(A + m, m_[0], m_[1], deg(math.atan2(-(q - p)[1], (q - p)[0])) + 180 + turn, Y=y, sx=(l + .06) / step, **more)


between = lambda f, a, b: (f - a) % 360 < (b - a) % 360
off = lambda f, c: abs((f - c + 180) % 360 - 180)
land_end = {k: q["f1"] + math.degrees(10.0 / q["r"](q["f1"])) for k, q in ramp.items()}

# ================================================================ the hill's stone: walls of the terraces, the slopes' sides, stairs
AX = 90.0      # the stairs from the market
def stone(edge, lo, ids, axis):
    """Both walls of a terrace, their gardens between, a rail on top."""
    cut = lambda f, w: any(off(f, a) * math.pi / 180 * edge(f) < w for a in axis); climbs = lambda f: any(between(f, ramp[i]["f0"], land_end[i]) for i in ids); lands = lambda f: any(between(f, ramp[i]["f1"] - 1.2, land_end[i]) for i in ids)
    G = [(a, 3.9) for a in axis]; mid = lambda i: (ramp[i]["f1"] + land_end[i]) / 2; open_ = [(mid(i), math.radians(land_end[i] - ramp[i]["f1"]) * edge(mid(i)) / 2 - .4) for i in ids]
    # the ground (2 m from point to point) runs out as far as edge + 2.6 below and falls from edge - 8 above: the walls' faces stand before it, slabs lie over it
    for d, y, q in ((1.9, lo, G), (-3.6, lo + 4, G + open_)): ring("terrace_wall", lambda f: edge(f) + d, 10, y, q); ring("terrace_walk", lambda f: edge(f) + d, 10, y, q, clear=False)
    ring("wall_foot", lambda f: edge(f) + 1.9, 10, lo, [(a, 4.9) for a in axis], skip=climbs)
    ring("balustrade", lambda f: edge(f) - 3.4, 5, lo + 8, [(a, 4.2) for a in axis] + open_)
    k = 0
    for f in np.arange(0, 360, math.degrees(2.3 / edge(0))):      # the garden band
        if climbs(f % 360) or cut(f, 5.2): continue
        k += 1; x, z = P(edge(f) - .5 + .3 * math.sin(f * 7), f); m = ["flowerbed_a", "rosebush_a", "flowerbed_b", "rosebush_b", "flowerbed_a", "topiary_a", "flowerbed_b", "rosebush_a"][k % 8]
        L.put(CL + m, x, z, f * 40, Y=lo + 4.03, s=.95 if "bed" in m else .8, clear=False)
        if k % 11 == 4: L.put(CL + ["cypress_a", "blossom_a", "cypress_b"][k % 3], x, z, f, Y=lo + 4.0, s=.62 if k % 3 == 1 else .8, clear=False)


stone(r2, T1, "ad", [AX]); stone(r3, T2, "bc", [AX])
STAIRS4 = [90.0, 180.0, 285.0, 0.0]
def round_plaza():
    for m, dr, step, y, w in (("terrace_wall", 1.9, 6.4, T3, 4.0), ("terrace_walk", 1.9, 6.4, T3, 4.0), ("balustrade", 2.1, 3.3, TOP, 4.3), ("wall_foot", 1.9, 6.4, T3, 4.9)):
        L_ = {"terrace_wall": 10, "wall_foot": 10, "terrace_walk": 10, "balustrade": 5}[m]; n0 = len(L.things); ring(m, lambda f: r4(f) + dr, step, y, [(a, w) for a in STAIRS4], clear=m != "terrace_walk")
        for t in L.things[n0:]: t["sx"] = round(t.get("sx", 1) * step / L_, 3)
        if m != "terrace_walk": L.occ[-(len(L.things) - n0):] = [L.foot(t) for t in L.things[n0:]]


round_plaza()
def flight(f, edge, lo, two=True):
    """Stairs straight up a terrace: two flights with a landing between."""
    for k, (dr, y) in enumerate(((8.6, 0), (-2.6, 4)) if two else ((3.4, 0),)): x, z = P(edge(f) + dr, f); L.put(A + "stairs", x, z, out(f), Y=lo + y)
    if two:
        x, z = P(edge(f) + 5.6, f); L.put(A + "terrace_walk", x, z, out(f), Y=lo, sx=.84, clear=False); x, z = P(edge(f) + 3.0, f); L.put(A + "terrace_wall", x, z, out(f), Y=lo - .06, sx=.8, clear=False)


flight(90, r2, T1); flight(90, r3, T2)
for f in STAIRS4: flight(f, r4, T3, False)


def slope(q):
    """The outer side of a slope: wall under wall, a rail that climbs with it, and the wall at its upper end."""
    lo = q["y0"]; f1 = land_end[q["id"]]; R = lambda f: q["r"](f) + q["half"] + 2.0; y = lambda f: lo + (q["y1"] - lo) * min(1, max(0, (f - q["f0"]) / (q["f1"] - q["f0"]))); n = int(math.radians(f1 - q["f0"]) * R(q["f0"]) / 5)
    for k in range(n):
        a, b = q["f0"] + (f1 - q["f0"]) * k / n, q["f0"] + (f1 - q["f0"]) * (k + 1) / n; c = (a + b) / 2; Y = y(b) - 3.98; p, s = np.array(P(R(a), a)), np.array(P(R(b), b)); m = (p + s) / 2; w = float(np.hypot(*(s - p))); yaw = deg(math.atan2(-(s - p)[1], (s - p)[0])) + 180
        if y(b) - lo < .5: continue
        L.put(A + "terrace_wall", m[0], m[1], yaw, Y=Y, sx=w / 10)
        if Y > lo + .1: L.put(A + "terrace_wall", m[0], m[1], yaw, Y=Y - 4, sx=w / 10)
        L.put(A + "balustrade", m[0], m[1], yaw, Y=y(b) + .02, sx=w / 5)
        L.put(A + "terrace_walk", m[0], m[1], yaw, Y=y(c) - 4.05, sx=w / 10, clear=False)      # between the rail and where the ground ends one fell in, and never got out (Ross)
        o = P(R(c) + 1.7, c); wd = w * (R(c) + 1.7) / R(c)
        L.put(A + "wall_foot", o[0], o[1], yaw, Y=lo, sx=wd / 10)
        if y(b) - lo > 1.6: L.put(A + "terrace_wall", o[0], o[1], yaw, Y=lo - 3.0, sx=wd / 10); L.put(CL + ["flowerbed_a", "rosebush_a", "flowerbed_b", "rosebush_b"][k % 4], o[0], o[1], k * 50, Y=lo + .95, s=.7, clear=False)
    a = f1 + .25; e = (r2 if lo == T1 else r3)(q["f1"]); r0, r1 = e - 6.0, R(f1) + .6; m = P((r0 + r1) / 2, a); w = r1 - r0
    for k in (0, 4): L.put(A + "terrace_wall", m[0], m[1], -a, Y=lo + k, sx=w / 10)      # looks along the way he came up
    for k in range(3): c = P(r0 + w * (k + .5) / 3, a - .3); L.put(A + "balustrade", c[0], c[1], -a, Y=lo + 8, sx=w / 15)


for q in flat.RAMPS: slope(q)

# ================================================================ the wall, the gates, the bridges
GATE = (0., 90., 180., 270.); HARB = 45.0
ring("wall", lambda f: rw(f), 12, T1, [(a, 9.4) for a in GATE] + [(HARB, 4.3)])
for a, name in zip(GATE, ("Aurenhal",) * 4):
    x, z = P(198, a); L.put(A + "gate", x, z, out(a), Y=T1)
    for s in (-1, 1):
        for r in (188.5, 206.5): x, z = P(r, a + s * math.degrees(6.4 / r)); L.put(A + "banner", x, z, out(a) + 90 * s, Y=T1)
    for r in (224, 264): x, z = P(r, a); L.put(A + "bridge", x, z, out(a), Y=T1)
    for s in (-1, 1): X, Z = P(244, a); u = (-math.sin(rad(a)) * s * 7.0, math.cos(rad(a)) * s * 7.0); L.put(A + "bridge_pier", X + u[0], Z + u[1], out(a), Y=T1); L.put(A + ("statue_a" if s > 0 else "statue_b"), X + u[0], Z + u[1], look(X + u[0], Z + u[1], X, Z), Y=T1)
for f in (14, 30, 39.6, 50.4, 64, 77, 103, 118, 134, 149, 165, 195, 211, 228, 243, 257, 283, 299, 315, 331, 346): x, z = P(rw(f) + .4, f); L.put(A + "wall_tower", x, z, out(f), Y=T1)
# the harbour stairs, the quay, swan boats
x, z = P(rw(HARB), HARB); L.put(A + "arch", x, z, out(HARB), Y=T1, s=1.3); x, z = P(rw(HARB) + 9.6, HARB); L.put(A + "stairs", x, z, out(HARB), Y=41.15); x, z = P(rw(HARB) + 3.2, HARB); L.put(A + "terrace_wall", x, z, out(HARB), Y=T1 - 4, sx=.84, clear=False)
qx, qz = 158, 158
L.run("town/gullsrest/quay", [P(213.6, f) for f in (38.6, 45, 51.4)], 8, Y=38.75)
for s, a in ((9, 30), (-9, 60)): x, z = P(219, HARB + s * .45); L.put(A + "swan_boat", x, z, out(HARB) + 80, Y=40, bob=.12)
for s in (-1, 1): x, z = P(211, HARB + s * 5.2); L.put(A + "lamp", x, z, out(HARB), Y=41.2)
x, z = P(208, HARB + 4.2); goods(L, x, z, 6); x, z = P(217.4, HARB - 1); L.put("props/rowboat", x, z, 20, Y=39.95, bob=.1); x, z = P(208.5, HARB - 4.4); L.put("props/fish_rack_a", x, z, 45); L.put("props/crate_b", x + 1.8, z - .9)

# ================================================================ ways that stay free
S1 = lambda f: rw(f) - 25.5 + 1.6 * math.sin(rad(f * 5)); S2 = lambda f: rw(f) - 44 + 1.8 * math.sin(rad(f * 7 + 40)); IN = lambda f: r2(f) + (15.4 if any(between(f, ramp[i]["f0"] - 6, land_end[i] + 3) for i in "ad") else 5.2)
S3 = lambda f: (r2(f) + r3(f)) / 2 - 1.8 + (3.4 if any(between(f, ramp[i]["f0"] - 5, land_end[i] + 3) for i in "bc") else 0); S3b = lambda f: r2(f) - 8.6; S4 = lambda f: r4(f) + 10.4
L.way(arc(0, 360, S1, 121), 3.2); L.way(arc(0, 360, S2, 121), 1.7); L.way(arc(0, 360, IN, 121), 2.0); L.way(arc(0, 360, S3, 91), 3.0); L.way(arc(0, 360, S3b, 91), 1.2); L.way(arc(0, 360, S4, 61), 2.6)
for a in GATE: L.way([P(206, a), P(IN(a), a)], 4.0)
L.way([(0, 206), (0, 122)], 5.0); L.way([P(r2(90) - 6, 90), P(r3(90) + 14, 90)], 4.6); L.way([P(r3(90) - 6, 90), P(44, 90)], 4.6)
for i in "ad": q = ramp[i]; L.way([P(q["r"](f), f) for f in np.arange(q["f0"] - 7, land_end[i], 3)], q["half"] + .6); L.way([P(q["r"](q["f1"] + 2), q["f1"] + 2.4), P(S3(q["f1"] + 2), q["f1"] + 2)], 4)
for i in "bc": q = ramp[i]; L.way([P(q["r"](f), f) for f in np.arange(q["f0"] - 7, land_end[i], 3)], q["half"] + .6); L.way([P(q["r"](q["f1"] + 3), q["f1"] + 3.4), P(S4(q["f1"] + 3), q["f1"] + 3)], 3.4)
LANES = [(24, 6), (HARB, 0), (66, -5), (113, 5), (131, -6), (158, 4), (201, -4), (222, 6), (318, 4), (334, -5)]      # crooked lanes from the wall to the hill
for f, w in LANES: L.way([P(rw(f) - 6, f), P(S1(f), f + w * .2), P(rw(f) - 35, f + w), P(S2(f), f + w * .6), P(IN(f), f - w * .3)], 1.9)
for f, w in ((20, 0), (120, 3), (145, -3), (205, 3), (303, 2), (330, -3)): L.way([P(r2(f) - 8, f), P(S3(f), f + w), P(r3(f) + 5, f)], 1.7)
L.way([P(186, HARB), P(200, HARB)], 3.4); L.free(158, 158, 14)
for i in "ad": L.free(*P(ramp[i]["r"](ramp[i]["f0"] - 6), ramp[i]["f0"] - 6), 7)


def flat_there(m, x, z, yaw, s=1., grow=.6):
    F = L.foot({"m": m, "x": x, "z": z, "yaw": rad(yaw), "s": s}, grow); h = high(x, z); Q = F + [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(F, F[1:] + F[:1])]
    return all(abs(high(*q) - h) < .35 for q in Q), Q


def fits(m, x, z, yaw, s=1., pad=.35):
    ok, Q = flat_there(m, x, z, yaw, s, 0)
    if not ok or L.near(x, z, 2.2): return False
    E = [((Q[k][0] * (1 - t) + Q[(k + 1) % 4][0] * t), (Q[k][1] * (1 - t) + Q[(k + 1) % 4][1] * t)) for k in range(4) for t in (0, .25, .5, .75)]
    return not any(L.near(p[0], p[1], pad) for p in E)


HOUSES = []
def row(f0, f1, r, inward, kinds, s=(.92, 1.06), pad=.35, limit=99, skip=0.):
    """Houses along a street, shoulder to shoulder, each a little out of line."""
    f = f0; last = None; n = 0
    while f < f1 and n < limit:
        done = False; order = [k for k in g.permutation(kinds) if k != last]
        for m in order:
            size = s[0] + (s[1] - s[0]) * g.random(); R = r(f) + (g.random() - .5) * 1.8; w = (KIT[A + m]["box"][1][0] - KIT[A + m]["box"][0][0]) * size; c = f + math.degrees(w / 2 / R); x, z = P(R, c); yaw = out(c) + (180 if inward else 0) + (g.random() - .5) * 9
            if fits(A + m, x, z, yaw, size, pad): L.put(A + m, x, z, yaw, s=size); HOUSES.append((x, z, yaw, m, size)); f = c + math.degrees((w / 2 + .15) / R); last = m; done = True; n += 1; break
        if not done or g.random() < skip: f += .5


ALL = ["house_a", "house_b", "house_c", "house_d", "house_e", "house_f", "house_narrow", "house_narrow"]
# ================================================================ the plaza and the third terrace
L.put(A + "plaza", 0, 0, 0, Y=TOP, clear=False); L.put(A + "zite_anchor", 0, 0, 0, Y=TOP + .04); L.free(0, 0, 33)
for f in (30, 60, 120, 150, 208, 240, 315, 335): x, z = P(29.6, f); L.put(A + ("statue_a" if f in (60, 120) else "statue_b" if f in (240, 315) else "lamp"), x, z, out(f) + 180, Y=TOP)
for f in (45, 135, 225, 300): x, z = P(29.0, f); L.put(A + "bench", x, z, out(f) + 180, Y=TOP); [L.put(A + "flower_urn", *P(29.2, f + q), 0, Y=TOP) for q in (-4.5, 4.5)]
L.spot("plaza", *P(15.5, 100), look(*P(15.5, 100), 0, 0));
# a ring of stalls, seats, banners and tubs of flowers about the Zite; the four ways to the stairs stay open, 6 m
SQ = Square(L, Y=TOP); SQ.floor = lambda x, z: 8.4 < math.hypot(x, z) < 27.5
for f in [90.0, 180.0, 285.0, 0.0]: SQ.low.append((*P(5, f), *P(33, f), 3.0))
for name, r, f in (("city_flowers", 17.5, 318), ("city_stall", 17.5, 226), ("city_books", 18.0, 340), ("city_stall", 18.5, 156), ("city_flowers", 20.5, 118), ("city_books", 20.0, 48), ("city_chess", 13.6, 208), ("city_chess", 20.5, 24), ("seat", 12.4, 330), ("seat_cat", 12.4, 232), ("seat", 12.4, 258), ("seat", 12.4, 306), ("seat_cat", 12.4, 150), ("seat", 12.4, 122), ("seat", 13.4, 20)):
    x, z = P(r, f); SQ.tell(name, x, z, look(x, z, 0, 0), within=3, turns=(0,))
for f in (90.0, 180.0, 285.0, 0.0):      # two banners at each stair, at the rim: in the ring, where one walks, they hung before the eye behind him
    for s in (-1, 1): x, z = P(28.6, f + s * 9.5); L.put(A + "banner", x, z, out(f) + 180 + (180 if s > 0 else 0), Y=TOP, s=.9); [L.put("props/flower_tub_" + "ab"[q > 0], *P(28.2, f + s * (9.5 + q)), 0, Y=TOP, s=.8) for q in (-1.7, 1.7)]
SQ.wide()


def big(m, r, f, yaw=None, s=1.): x, z = P(r, f); y = out(f) + 180 if yaw is None else yaw; ok, _ = flat_there(A + m, x, z, y, s, 0); print("   %-14s at %5.0f %5.0f %s" % (m, x, z, "" if ok else "NOT LEVEL")); L.put(A + m, x, z, y, s=s); return L.frame(x, z, y)


crown = big("crown_hall", 52.6, 243, s=1.07); big("temple", 49.4, 140, s=.94); tower = big("mages_tower", 53.5, 0)
f = tower; f.spot("tower", 5.2, 9.8, 0)
x, z = P(50, 337); my = L.frame(x, z, 60); L.put(A + "orrery", x, z, 0, y=2.6, spin=["y", .35], bob=.2, clear=False); L.put(A + "pavilion", x, z, 20, s=1.15); L.put(A + "book_ring", *P(48, 352), 0, y=3.4, spin=["y", -.3], bob=.3, clear=False)
L.spot("trainer_magician", *P(45, 344), 160); L.spot("mages_yard", *P(46, 329), 200)
for f, r in ((322, 47), (347, 57), (15, 51), (19, 45.5)): L.put("props/orb", *P(r, f), f)
for f, r in ((325, 53), (343, 52), (12, 45)): L.put("props/book_stand_a", *P(r, f), look(*P(r, f), *P(48, 336)))
def spires(R, fs, s, n):
    k = 0
    for f in fs:
        if k >= n: break
        x, z = P(R(f), f)
        if min([math.hypot(x - t["x"], z - t["z"]) for t in L.things if t["m"] == A + "spire"] or [99]) > 24 and fits(A + "spire", x, z, out(f), s): L.put(A + "spire", x, z, out(f) + 180, s=s); k += 1
    print("   spires:", k)


spires(lambda f: r3(f) - 14.4, (75, 105, 197, 262, 305, 180, 285, 230, 330, 40, 60, 160, 215), 1.5, 6)
row(20, 80, lambda f: r3(f) - 13.4, True, ["house_a", "house_c", "house_f", "house_narrow"], limit=5); row(100, 130, lambda f: r3(f) - 13.4, True, ["house_b", "house_c", "house_a"], limit=2); row(155, 222, lambda f: r3(f) - 13.2, True, ["house_c", "house_a", "house_f", "house_narrow"]); row(292, 325, lambda f: r3(f) - 13.4, True, ["house_e", "house_a", "house_narrow"])
# ================================================================ the second terrace: warriors in the west, the inn above the market
wh = big("warriors_hall", 94.5, 190, 90 - 190 + 180 + 78); L.spot("warriors_hall", *wh.at(3.8, 11.6), 90 - 190 + 180 + 78)
wx, wz = P(97.5, 171.5); L.free(wx, wz, 9.5) if 0 else None; yf = L.frame(*P(104.0, 172.5), out(172.5) + 180)
for k in range(4): yf.put("props/dummy_a", -6 + k * 2.9, -1.2, 0)
yf.put("props/target_a", 6.2, -1.8, -10); yf.put("props/weapon_rack_a", -8.6, .6, 70); yf.put("props/armour_stand_a", -8.8, 2.6, 80); yf.spot("warriors_yard", -3.0, 2.2, 180); yf.spot("trainer_warrior", 2.6, 2.6, 10);
for q in (-11, 11): yf.put(A + "banner", q, -1.8, 0)
inn = big("inn", 83.6, 108, out(108)); inn.spot("inn", 1.6, 8.6, 0); inn.spot("inn_kitchen", 6.4, 8.0, 20); inn.spot("inn_bench", -4.2, 16.8, 15)
for x, z in ((-6.2, 14.6), (-1.4, 16.6), (4.6, 14.8)): inn.put("props/table_a", x, z, 10 * x); inn.put("props/stool_a", x - .8, z + 1.0); inn.put("props/stool_a", x + .7, z + .9); inn.put("props/stool_a", x + .2, z - 1.0)
inn.put(A + "pergola", 9.4, 15.0, 0); inn.put(CL + "blossom_a", -10.4, 14.8, 0, s=.8); inn.put(A + "sign_c", 1.6, 4.9, 0, y=3.4, clear=False)
lib = big("house_f", 81.6, 127, out(127), 1.2); lib.spot("library", 0, 8.4, 0); lib.put("props/bookshelf_a", 3.8, 6.9, 0); lib.put("props/book_stand_a", -3.4, 7.6, 20); lib.put(A + "book_ring", 0, 7.4, 0, y=4.6, s=.6, spin=["y", .4], bob=.2, clear=False)
big("bell_tower", 103.8, 74)
spires(lambda f: r2(f) - 16.2, (20, 60, 100, 140, 210, 240, 300, 335, 10, 80, 165, 260, 285, 320), 1.3, 7)
row(0, 86, lambda f: r2(f) - 15.2, True, ALL, skip=.12); row(94, 180, lambda f: r2(f) - 15.2, True, ALL, skip=.12); row(196, 352, lambda f: r2(f) - 15.2, True, ALL, skip=.18)
row(66, 88, lambda f: r3(f) + 10.4, False, ALL); row(93, 220, lambda f: r3(f) + 10.4, False, ALL, skip=.1); row(284, 372, lambda f: r3(f) + 10.4, False, ALL, skip=.1)

# ================================================================ the outer town
# south: the market
# whoever a hero needs every day stands here together, not up and down the hill (Roland, GD, after Ross's walk of 400 seconds): all within 40 m of the stone
L.spot("waystone", -10.8, 152.0, 80); L.free(-10.8, 152.0, 4.4)
for f, n in ((97.3, "smith_weapons"), (101.8, "smith_armour")):
    s = big("smithy", 180, f, out(f) + 180); s.spot(n, -3.2, 7.0, 0); s.put("props/anvil_a", -1.6, 6.6, 20); s.put("props/weapon_rack_a" if n != "smith_armour" else "props/armour_stand_a", -5.4, 6.2, 0); s.put(A + "sign_d", 2.6, 5.4, 0, y=3.4, clear=False); s.put("props/barrel_b", 5.4, 6.2); s.put("props/crate_a", 4.6, 6.8, 20)
L.spot("smith_street", *P(171.0, 105.4), out(105.4) + 200)
apo = big("house_e", 180, 83.9, out(83.9) + 180); apo.spot("apothecary", -.8, 7.2, 0); apo.put(A + "sign_b", 0, 5.0, 0, y=3.2, clear=False); apo.put("props/pot_a", -3.0, 6.2); apo.put("props/pot_b", -3.8, 6.4); apo.put("props/cauldron_a", 3.4, 6.6)
tail = big("house_b", 180, 80.1, out(80.1) + 180); tail.spot("tailor", -1.6, 7.3, 0); tail.put(A + "sign_a", 0, 5.0, 0, y=3.2, clear=False); tail.put("props/laundry", -4.4, 6.6, 0)
st = big("stables", 180, 74.7, out(74.7) + 180); st.spot("stables", 2, 7.4, 0); st.put("props/hay_a", -8, 6.2); st.put("props/hay_a", -9.2, 6.6, 30); st.put("props/barrel_a", 5.6, 5.8); st.put("props/cart_a", 8.2, 6.8, 80)
L.put("props/quest_board", -21.4, 144.6, 96); L.spot("bounties", -19.4, 146.6, 90)
sq = (0, 153); L.free(0, 153, 9); mk = big("market_hall", 154, 101.5, 90); L.put(A + "fountain", 17, 151, 0); L.put(A + "statue_b", *P(136, 79), 180)
for k, (x, z, yaw) in enumerate(((9.5, 140.5, 200), (13.5, 137.5, 215), (-9.2, 139.6, 160), (9.8, 163.6, -50), (14.6, 166.6, -20), (-9.6, 167.4, 40), (20.6, 163.4, 10), (24.6, 158.0, -60), (25.8, 143.8, -110), (20.4, 138.8, 205))): L.put(A + "stall_" + "abc"[k % 3], x, z, yaw); goods(L, x + 2.3 * math.cos(rad(yaw)), z - 2.3 * math.sin(rad(yaw)), 3, .8)
for k, (x, z) in enumerate(((-26, 151), (-22, 155.5), (-34, 156), (-30, 151))): L.put(A + "stall_" + "bca"[k % 3], x, z, 90 * k + 20)
L.spot("market", 6.4, 146, 200); L.spot("square", 7.4, 157, 150); L.spot("garden", *P(154, 262), 100)
for x, z in ((8.2, 131.8), (-8.2, 131.8), (8.2, 171), (-8.2, 175)): L.put(A + "lamp", x, z, look(x, z, 0, z))
for z in (135.4, 160.5):      # flags over the market street, from pole to pole, higher than the eye that comes in with him
    L.put("props/bunting", 0, z, 0, y=8.3, s=2.45, clear=False, solid="no"); L.put(A + "banner", 7.4, z, 0, s=1.33); L.put(A + "banner", -7.4, z, 180, s=1.33)
L.free(8, 158, 4)
L.spot("gate_west", *P(186, 181.6), -75); L.spot("gate_east", *P(186, 1.8), 75); L.spot("gate_south", *P(186, 88.3), 20); L.spot("gate_north", *P(186, 271.8), 160)
# north: the blossom gardens, water in white stone
GA = lambda r, f: P(rw(f) - 196 + r, f)
def garden(f0, f1):
    fm = (f0 + f1) / 2; run = [GA(158, f) for f in np.linspace(f0 + 3.6, f1 - 3.6, 5)]; L.run(A + "canal", [p for p in run], 8, turn=90, skip=[]); [L.put(A + "canal_basin", *GA(158, f), 0) for f in (f0 + 1.9, f1 - 1.9)]
    for f in (fm - 5.2, fm + 6.4): L.put(A + "canal_bridge", *GA(158, f), out(f), y=.0); L.way([GA(146, f), GA(171, f)], 1.5)
    x, z = GA(148.5, fm); L.put(A + "pavilion", x, z, out(fm)); 
    for k, f in enumerate(np.arange(f0 + 1, f1, 3.3)):
        for r in ((165.2, 151.4) if k % 2 else (166.2, 144.6)):
            x, z = GA(r + 1.2 * math.sin(k * 2.1), f)
            if not L.near(x, z, 1.0): L.put(CL + ["blossom_a", "blossom_b", "blossom_c"][k % 3], x, z, k * 70, s=.85 + .2 * g.random())
    for k in range(40):
        f = f0 + (f1 - f0) * g.random(); r = 143 + 25 * g.random(); x, z = GA(r, f)
        if not L.near(x, z, .9): L.put(CL + ["flowerbed_a", "flowerbed_b", "rosebush_a", "rosebush_b", "topiary_a", "flowerbed_b"][k % 6], x, z, k * 33, s=.8)
    for f in (f0 + 6, f1 - 6): x, z = GA(152.4, f); L.near(x, z, .8) or L.put(A + "bench", x, z, out(f))
    for f in np.arange(f0 + 1, f1, 7): x, z = GA(167.6, f); L.near(x, z, .3) or L.put(A + "lamp", x, z, out(f))


garden(236, 266); garden(274, 306); L.put(A + "glasshouse", *GA(180, 252), out(252) + 180); L.put(A + "swan_boat", *GA(158, 251.4), 0, y=.2, s=.5, bob=.03)
for f in (249, 262, 279, 292, 304): L.put(A + "pergola", *GA(181, f), out(f)); 
# houses: along the wall, along the street, along the lane; spires stand up out of the roofs
spires(lambda f: rw(f) - 34, range(26, 360, 29), 1.12, 6); spires(lambda f: rw(f) - 15.5, range(12, 360, 31), 1.12, 6)
row(4, 86, lambda f: rw(f) - 15.4, True, ALL, skip=.1); row(94, 176, lambda f: rw(f) - 15.4, True, ALL, skip=.1); row(184, 236, lambda f: rw(f) - 15.4, True, ALL, skip=.1); row(308, 356, lambda f: rw(f) - 15.4, True, ALL, skip=.1)
row(4, 76, lambda f: rw(f) - 34.6, False, ALL, skip=.1); row(108, 176, lambda f: rw(f) - 34.6, False, ALL, skip=.1); row(184, 234, lambda f: rw(f) - 34.6, False, ALL, skip=.1); row(309, 356, lambda f: rw(f) - 34.6, False, ALL, skip=.1)
for a, b in ((4, 78), (160, 176), (184, 232), (240, 300)): row(a, b, lambda f: IN(f) + 8.2, True, ["house_narrow", "house_a", "house_d"], pad=.2, skip=.35)
print("   houses:", len(HOUSES))
# lanes that go under a house
for f, w in LANES:
    for r, q in ((rw(f) - 34.6, w), (rw(f) - 15.4, .1 * w)):
        x, z = P(r, f + q)
        if (f, r) and flat_there(A + "arch_house", x, z, out(f + q), 1)[0] and not any(math.hypot(x - h[0], z - h[1]) < 9.6 for h in HOUSES): L.put(A + "arch_house", x, z, out(f + q)); HOUSES.append((x, z, 0, "arch_house", 1)); break

# ================================================================ small life
def by_street(R, half, every, f0=0., f1=360.):
    f = f0; s = 1
    while f < f1:
        r = R(f) + s * half; x, z = P(r, f)
        if abs(high(x, z) - high(*P(R(f), f))) < .2 and not L.on(x, z, .3): L.put(A + "lamp", x, z, out(f) + (180 if s > 0 else 0))
        f += math.degrees(every / R(f)); s = -s


by_street(S1, 3.0, 17); by_street(S3, 2.8, 16); by_street(S4, 3.4, 15); by_street(IN, 1.8, 24); by_street(S2, 1.5, 22)
for k, (x, z, yaw, m, s) in enumerate(HOUSES):      # at their feet
    if m == "arch_house": continue
    f = L.frame(x, z, yaw); b = KIT[A + m]["box"]; w, d = b[1][0] * s, b[1][2] * s - .9
    for q in range(2 + k % 2):
        m2 = ["town/millbrook/flowerbox", CL + "flowerbed_a", "props/barrel_a", A + "flower_urn", "props/crate_a", CL + "rosebush_a", "props/bench_a", "props/basket_a", "props/pot_b"][(k * 3 + q * 4) % 9]; px = (-1 if q % 2 else 1) * w * (.55 + .2 * g.random()); X, Z = f.at(px, d + .1)
        door = KIT[A + m].get("doors", [[0, 0, 0]])[0][0] * s
        if abs(px - door) > 1.7 and abs(high(X, Z) - high(x, z)) < .2 and not L.on(X, Z, .35): f.put(m2, px, d + .1, 0, s=.9)
for a, b, r, n in ((8, 80, lambda f: rw(f) - 25, 9), (100, 172, lambda f: rw(f) - 25, 9), (186, 232, lambda f: rw(f) - 25, 6), (100, 215, S3, 7), (300, 380, S3, 6)):      # little flags over the streets
    for f in np.linspace(a, b, n): x, z = P(r(f), f); L.put("props/bunting", x, z, -f, y=7.4 + g.random(), s=1.9, clear=False, solid="no")
row_ = [CL + "blossom_a", CL + "blossom_b", CL + "plane_a", CL + "cypress_a", CL + "topiary_a"]
def tree(r, f, m, s): x, z = P(r, f); (not L.near(x, z, 1.1) and flat_there(m, x, z, 0)[0]) and L.put(m, x, z, f * 9, s=s)
for f in np.arange(0, 360, 2.2): tree(IN(f) + 3.4, f, row_[int(g.integers(5))], .55 + .3 * g.random()); tree(S1(f) + 4.4 * (1 if int(f) % 2 else -1), f, row_[int(g.integers(5))], .5 + .25 * g.random()); tree(S3(f) + 4.6 * (1 if int(f) % 2 else -1), f, row_[int(g.integers(5))], .5 + .2 * g.random()); tree(S4(f) + 4.2, f, row_[3 + int(g.integers(2))], .7)
L.strew([CL + "flowerbed_a", CL + "flowerbed_b", CL + "rosebush_a", CL + "hedge_a", CL + "rosebush_b"], 150, lambda x, z: 38 < math.hypot(x, z) < 188 and flat_there(CL + "flowerbed_a", x, z, 0)[0], .7, s=(.7, .95)); L.strew(["props/barrel_a", "props/crate_b", "props/sack_a", "props/cart_a", "props/laundry", "props/woodpile_a", "props/barrel_b", "props/crate_a"], 90, lambda x, z: 128 < math.hypot(x, z) < 186, .5, s=(.95, 1.05))
for f in np.arange(3, 360, 5.4):      # green between the wall and the lake
    x, z = P(rw(f) + 5.2, f)
    if min(off(f, a) for a in GATE) > 5 and off(f, HARB) > 8 and high(x, z) > 43: L.put(CL + ["cypress_a", "rosebush_a", "blossom_a", "cypress_b", "rosebush_b"][int(f) % 5], x, z, f * 7, s=.8 + .3 * g.random(), clear=False)
stalls(L, scribe=(3.2, 139, 315)); loom(L)
L.done()
