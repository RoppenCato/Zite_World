"""The seven other hubs. Read lay.py and bits.py first. Owner: Chuck.      python tools/places/hubs2.py [lanternroot anvilrest saffra stiltmere emberhall gullsrest lastlight]"""
from bits import *
from squares import Square, STORIES
from stalls import stalls, loom


EDGE = {"anvilrest": ["nature/dragonspine/heather_a", "nature/dragonspine/alpine_a", "nature/dragonspine/heather_a"], "emberhall": ["nature/frostfang/frostflower_a"], "lastlight": ["nature/evernight/starflower_a", "nature/evernight/violetgrass_a", "nature/evernight/violetgrass_a"],
        "saffra": ["nature/goldsands/desertrose_a", "nature/goldsands/aloe_a"], "gullsrest": ["nature/stormcoast/thrift_a", "nature/stormcoast/thrift_a", "nature/sunblossom/daisy_a"]}      # what grows in the joints


def wayside(L, x, z, r):
    """Goes a way within r of the place? (things that stand do not count)"""
    for P, h in L.ways:
        for a, b in zip(P, P[1:]):
            d = b - a; t = max(0, min(1, ((x - a[0]) * d[0] + (z - a[1]) * d[1]) / max(1e-9, d @ d)))
            if math.hypot(a[0] + d[0] * t - x, a[1] + d[1] * t - z) < h + r: return True
    return False


def ring(L, m, long, cx, cz, r, a0=0., a1=360., wob=1.2, open_=.45, **more):
    """A wall round a place that opens by itself where a way goes through."""
    n = max(3, round(math.radians(a1 - a0) * r / long)); R = lambda a: r + wob * math.sin(rad(a * 5))
    P_ = []
    for k in range(n):
        a, b = a0 + (a1 - a0) * k / n, a0 + (a1 - a0) * (k + 1) / n; p, q = polar(cx, cz, R(a), a), polar(cx, cz, R(b), b); x, z = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2; w = math.hypot(q[0] - p[0], q[1] - p[1])
        if wayside(L, x, z, long * open_) or wet(x, z): continue
        P_.append((k, x, z, deg(math.atan2(-(q[1] - p[1]), q[0] - p[0])), w / long))
    K = {q[0] % n if a1 - a0 >= 360 else q[0] for q in P_}
    for k, x, z, yaw, sx in P_:
        if any((k + d) % n in K if a1 - a0 >= 360 else k + d in K for d in (-1, 1)): L.put(m, x, z, yaw, sx=sx, **more)      # no piece stands alone between two gaps


def gate_on(L, m, name, r, say=None, cx=None, cz=None, **more):
    """A gate where a road leaves the ring; looks outwards. -> its frame"""
    cx, cz = L.cx if cx is None else cx, L.cz if cz is None else cz; R = road(name); k = min(range(len(R)), key=lambda i: math.hypot(R[i][0] - cx, R[i][1] - cz)); R = R[k:] if len(R) - k > k else R[:k + 1][::-1]
    for (x, z, a) in along(R, .5):
        if math.hypot(x - cx, z - cz) > r: L.put(m, x, z, a, **({"say": say} if say else {}), **more); return L.frame(x, z, a)


def lanternroot():
    """Three hollow giants round a lantern well, bridges high up between the crowns, mushrooms that light the ways: the wood's own village."""
    T = "town/lanternroot/"; MW = "nature/moonwhisper/"; cx, cz = -830, 900; L = Lay("lanternroot", cx, cz, 78, seed=21, home=(-824, 904)); L.paths = True; at = lambda r, a: polar(cx, cz, r, a); face = lambda x, z: look(x, z, cx, cz)
    L.put(T + "well", cx - 1.5, cz + 1, 30); L.free(cx, cz, 8.5)
    for a in (132, 183, 234, 294.7): x, z = at(9.2, a); L.put(T + "lantern_string", x, z, face(x, z), clear=False)      # open in the south, where one comes in, in the north-east before inn and seller, and at 38 before the waystone
    # the three giants
    A = (-853, 878); B = (-806, 881); C = (-808, 925)
    L.put(T + "roothouse_a", *A, face(*A)); L.put(T + "roothouse_b", *B, face(*B)); L.put(T + "roothouse_c", *C, face(*C))
    L.spot("elder", *L.frame(*C, face(*C)).at(3.0, 7.4), face(*C)); f = L.frame(*B, face(*B)); f.spot("inn", 2.6, 7.6, 0); [f.put("props/table_a", x, z, 20 * x) for x, z in ((-5.2, 7.2), (6.2, 8.2))]; [f.put("props/stool_a", x, z) for x, z in ((-6.0, 8.2), (-4.4, 8.3), (5.6, 9.3), (7.1, 9.2))]; f.put(T + "mushroom_lamp_b", -2.6, 7.0)
    # up: a stair, platforms round two elder trees, rope bridges between them; from the last one sees the whole village
    S = (-849.5, 915.5); q = L.frame(*S, 90); L.put(T + "spiral_stair", *S, 90, y=-.05); L.put(T + "stair_walk", *S, 90, y=4.95, clear=False); P1 = q.at(0, -5.85); hub = high(*S) + 4.95; P2 = (P1[0], P1[1] + 17.2); P3 = (P2[0] + 17.2, P2[1])      # his railings have a gap to each of the four winds
    for k, p in enumerate((P1, P2, P3)): L.put(T + "platform", *p, 0, Y=hub, clear=False); L.put(MW + ["moontree_a", "moontree_c", "moontree_b"][k], *p, 40 * k, s=1.25); L.goals.append((p[0] + 2.2, p[1], hub, "platform %d" % (k + 1)))
    for a, b in ((P1, P2), (P2, P3)): L.put(T + "rope_bridge", (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, look(*a, *b), Y=hub, clear=False)
    L.spot("lookout", *q.at(1.2, 5.6), 100); L.put("props/target_a", *q.at(4.6, 4.2), 60); L.put("props/log_seat" if "props/log_seat" in KIT else "props/stool_a", *q.at(2.6, 6.6), 0);      # the hunter stands at the foot of the stair, not up in the tree where nobody found him (Ross)
    L.put("props/chest_a", P2[0] + 1.6, P2[1] + 1.9, 200, Y=hub, clear=False) if 0 else None; L.put("props/rug_a", P3[0] + 2.0, P3[1] + .8, 90, Y=hub, clear=False)
    # small houses in mushroom caps, each with its work
    for m, x, z in (("mushroom_house_a", -831, 872), ("mushroom_house_b", -857, 897), ("mushroom_house_a", -796, 899.5), ("mushroom_house_b", -806, 948), ("mushroom_house_b", -782, 919), ("mushroom_house_a", -868, 926), ("mushroom_house_a", -851, 855)):
        L.put(T + m, x, z, face(x, z) + (x % 5 - 2) * 4); f = L.frame(x, z, face(x, z)); f.put(T + "mushroom_lamp_a", 2.8, 4.0); f.put(["props/pot_a", "props/basket_a", "props/barrel_a"][int(x) % 3], -2.6, 3.8); f.put(MW + "glowfern_a", -4.2, 1.0)
    f = L.frame(-857, 897, 81); f.put("props/forge", 5.8, -1.0, -20); f.put("props/anvil_a", 5.4, 2.2, 60); f.put("props/weapon_rack_a", 8.2, 1.6, -40); f.spot("smith", 4.0, 2.6, 20)
    L.spot("tailor", *L.frame(-796, 899.5, face(-796, 899.5)).at(.8, 4.6), face(-796, 899.5)); L.frame(-796, 899.5, face(-796, 899.5)).put("props/laundry", 6.0, 1.4, 60)
    L.put("town/millbrook/stall_b", -815.5, 889.4, face(-815.5, 889.4)); L.spot("seller", *L.frame(-815.5, 889.4, face(-815.5, 889.4)).at(0, -1.5), face(-815.5, 889.4), behind=True); goods(L, -812.4, 893.0, 4)
    yard(L, -795.5, 925.5, -100, 2).spot("trainer_warrior", 0, 1.6, 0)
    m = L.frame(-838.5, 881.5, 40); m.put("props/orb", -2.0, -1.0); m.put("props/book_stand_a", 1.7, -.6, -20); m.put("props/rug_a", 0, 0, 0, clear=False); m.put(MW + "crystal_b", -3.4, .8); m.put(MW + "crystal_a", 3.4, .4); m.spot("trainer_magician", 0, .4, 0); m.put("town/aurenhal/book_ring", 0, 0, 0, y=3.6, s=.5, spin=["y", .3], bob=.2, clear=False)
    L.spot("square", *at(5.4, 215), 40); L.spot("waystone", -817.4, 909.4, 230); L.free(-817.4, 909.4, 3.6); L.put("props/quest_board", *at(11.6, 128), face(*at(11.6, 128))); signpost(L, *at(9.4, 278), ["anvilrest", "millbrook", ("The Moonpool", -1000, 940)])
    for name in ("millbrook-lanternroot", "lanternroot-anvilrest"): gate_on(L, T + "gate", name, 47, say="Lanternroot"); lamps(L, road(name, (cx, cz, 76))[::(1 if name[0] == "m" else -1)], 13, 3.9, T + "mushroom_lamp_c", 6, face=False)
    for name in ("moonpool", "hunter_lantern"): lamps(L, road(name, (cx, cz, 70)), 14, 3.0, T + "mushroom_lamp_b", 13, face=False)
    for x, z in (at(9.6, 60), at(9.6, 330), at(8.8, 160)): L.put(T + "bench", x, z, face(x, z))
    S = Square(L); S.tell("reading", -7, -7); S.tell("broth", 6.5, -7); S.tell("chess", 7, 3.5); S.tell("crates_cat", -9, 4); S.tell("moontubs", -4, -7); S.tell("moontubs", 6.5, 9.5); S.tell("moontubs", -6.6, 9); S.wide()
    d = lambda x, z: math.hypot(x - cx, z - cz); L.strew([MW + "elder_a", MW + "elder_b", MW + "elder_c"], 7, lambda x, z: 50 < d(x, z) < 76, 7, s=(.8, 1.05)); L.strew([MW + "moontree_a", MW + "moontree_b", MW + "moontree_c"], 16, lambda x, z: 32 < d(x, z) < 76, 3.2)
    L.strew([MW + "glowcap_a", MW + "glowcap_b", MW + "glowcap_c", MW + "glowcap_a"], 26, lambda x, z: 13 < d(x, z) < 72, 1.4, s=(.6, 1.1)); L.strew([MW + "glowfern_a", MW + "moonflower_a", MW + "moonflower_a", T + "mushroom_lamp_a"], 110, lambda x, z: 11 < d(x, z) < 70, .5); L.strew([MW + "root_a", MW + "root_b"], 7, lambda x, z: 26 < d(x, z) < 74, 2.6, s=(.7, 1.)); L.strew([MW + "crystal_a", MW + "crystal_b", MW + "rock_a", MW + "rock_b"], 16, lambda x, z: 24 < d(x, z) < 74, 1.2)
    L.shift(("mushroom_lamp_c",), -834.66, 896.51, .3, -2.9, -.8); L.away("mushroom_lamp_c", (-800.51, 900.78, .3))      # Thessaly stood in the one (Ross), the tailor in the other: his stall has a lamp
    stalls(L, scribe=(-805.4, 893.4, 285)); loom(L)
    return L.done(cell=.25)


def anvilrest():
    """A gate into the mountain as high as a tower, its forge open to the village, a great bell, violet stone and gold."""
    T = "town/anvilrest/"; D = "nature/dragonspine/"; cx, cz = -860, -10; L = Lay("anvilrest", cx, cz, 76, seed=22, home=(-850, -12)); L.paths = True; face = lambda x, z: look(x, z, cx, cz)
    L.put(T + "statue", -866.8, -13.2, 60, s=1.25); L.free(cx, cz, 7)
    for x, z in ((-852.5, -2.5), (-866.5, -2.6), (-853.0, -20.0), (-869.8, -20.5)): L.put(T + "brazier", x, z, face(x, z))
    # the gate in the cliff, its stairs, walls along the foot of the rock
    gx = -900.5; L.put(T + "hold_gate", gx, -12, 90, s=1.25); [L.put("nature/dragonspine/boulder_a", gx - 4.6, z, z * 40, s=2.2, Y=104.6, clear=False) for z in (-15.0, -12.0, -9.0)]; L.way([(gx + 5, -12), (-872, -11)], 4.0); L.spot("mine", gx + 9.4, -8.4, 60); [L.put(T + "banner", gx + 7.4, -12 + s * 9.0, 90) for s in (-1, 1)]; [L.put(T + "statue", gx + 9.0, -12 + s * 7.0, 90 - s * 20, s=.9) for s in (-1, 1)]
    for z in (-33, 11): L.put(T + "hold_tower", -899.0, z, 90)
    L.run(T + "hold_wall", [(-898.8, 7.6), (-898.8, 1.0)][::-1], 8); L.run(T + "hold_wall", [(-898.8, -29.6), (-898.8, -24)], 8)
    L.put("props/cart_a", -888.5, 1.8, 70); L.put(D + "crystal_c", -891.4, 3.4, 0); L.put(D + "crystal_b", -890.0, 4.6, 40); goods(L, -893.6, -24.6, 6)
    # the forge, open to the square: one sees it glow from the road
    L.put(T + "great_forge", -874, -36, 32); f = L.frame(-874, -36, 32); f.put(T + "anvil", 2.6, 5.4, 30); f.put(T + "anvil", -2.6, 5.8, -20); f.put("props/weapon_rack_a", 6.2, 1.0, 60); f.put("props/armour_stand_a", 6.4, 3.2, 70); f.spot("smith", .4, 5.8, 0); f.put("props/barrel_b", -5.6, 3.8); f.put("props/crate_a", -5.9, 2.6)
    L.put(T + "hall", -838, -44, -22); h = L.frame(-838, -44, -22); h.spot("hall", 2.6, 8.8, 0); h.put(T + "banner", -6.2, 7.8, 0); h.put(T + "banner", 6.2, 7.8, 0); h.put(T + "brazier", -3.8, 9.2)
    L.put(T + "dwarf_house_b", -834, 9, -120); i = L.frame(-834, 9, -120); i.spot("inn", .8, 5.4, 0); i.put("props/table_a", 3.8, 5.8, 10); i.put("props/stool_a", 3.0, 6.9); i.put("props/stool_a", 4.6, 6.9); i.put("props/barrel_a", -4.8, 3.6); i.put("props/barrel_a", -4.9, 2.6); i.put("town/aurenhal/sign_c", -3.0, 3.9, 0, y=2.7, clear=False)
    for m, x, z in (("a", -889, 15), ("b", -816, -34), ("a", -812, -2), ("b", -852, 24), ("a", -872, 36), ("a", -873, -58), ("b", -840, 32), ("b", -818, -58)):
        L.put(T + "dwarf_house_" + m, x, z, face(x, z) + 14 * math.sin(x)); q = L.frame(x, z, face(x, z)); q.put(["props/woodpile_a", "props/barrel_a", "props/crate_b"][int(x) % 3], -5.4, 2.6, 90); q.put(T + "lamp", 4.6, 5.2, 0)
    g = L.frame(-889, 15, face(-889, 15)); g.put("town/aurenhal/stall_c", 5.6, 6.6, 30); g.spot("gems", 5.4, 8.6, 30); g.put(D + "crystal_a", 3.4, 5.6)
    L.put("town/millbrook/stall_a", -849.6, 6.8, 185); L.spot("seller", *L.frame(-849.6, 6.8, 185).at(0, -1.5), 185, behind=True); goods(L, -846, 8.8, 4)
    yard(L, -836, -22, -70, 3).spot("trainer_warrior", 0, 1.4, 0)
    m = L.frame(-883, -27, 60); m.put(D + "crystal_c", -2.8, -1.4); m.put(D + "crystal_b", 2.8, -1.2); m.put("props/orb", 1.8, .8); m.put("props/book_stand_a", -1.8, .8, 20); m.spot("trainer_magician", 0, 1.0, 0)
    L.put(T + "great_bell", -845.5, -26.5, 20, s=1.05); L.spot("bell", -848.6, -24.2, -30); L.spot("waystone", -871.4, -1.2, 60) if 0 else L.spot("waystone", -867.0, 6.4, 150); L.free(-867.0, 6.4, 3.6)
    L.spot("bridge", -823, -11.8, 70); L.put("props/crate_b", -821.6, -10.6); L.put("props/quest_board", -866.4, -21.8, 20); signpost(L, -853.6, -26.6 + 1.0, ["emberhall", "aurenhal", "lanternroot"])
    for n in ("anvilrest-aurenhal", "anvilrest-emberhall", "lanternroot-anvilrest"): R = road(n, (cx, cz, 74)); lamps(L, R if math.hypot(R[0][0] - cx, R[0][1] - cz) < 9 else R[::-1], 15, 4.2, T + "lamp", 12)
    e = gate_on(L, "town/anvilrest/hold_tower", "anvilrest-aurenhal", 60) if 0 else None
    R = road("anvilrest-aurenhal"); x, z, a = next(p for p in along(R if math.hypot(R[0][0] - cx, R[0][1] - cz) < 9 else R[::-1], 1) if math.hypot(p[0] - cx, p[1] - cz) > 58); q = L.frame(x, z, a)
    for s in (-1, 1): q.put(T + "hold_tower", s * 7.4, 0, 0, s=.9); q.put(T + "hold_wall", s * 14.6, 0, 0); q.put(T + "banner", s * 3.6, 1.0, 0)
    S = Square(L); S.tell("miners", -14, -5); S.tell("smithy_out", 9, -8); S.tell("brewer", 11, .5); S.tell("chess", -10.5, 2.5); S.tell("unload", 13, -12); S.tell("crates_cat", 5.5, -9); S.tell("table", -3, -15, within=5); S.tell("tubs", -3.4, -6); S.tell("tubs", 6.5, 3.5); S.tell("fruit", -11.5, 10); S.tell("tubs", -9.5, -6.5)
    S.beds(T + "lamp", "props/flower_tub_a", 20); S.edges(EDGE["anvilrest"], 60); S.wide()
    d = lambda x, z: math.hypot(x - cx, z - cz); L.strew([D + "pine_a", D + "pine_b", D + "pine_c"], 26, lambda x, z: 36 < d(x, z) < 74 and x > -896, 2.6, s=(.7, 1.05)); L.strew([D + "crystal_a", D + "crystal_b", D + "crystal_c", D + "rock_a", D + "rock_b", D + "rock_d"], 34, lambda x, z: 22 < d(x, z) < 74, 1.1); L.strew(["nature/crownlands/flowerbed_a", "nature/crownlands/rosebush_b"], 14, lambda x, z: 10 < d(x, z) < 48, 1.0, s=(.6, .9))
    stalls(L, tailor=(-854, 11.4, 195), scribe=(-844, 13.4, 255))
    return L.done()


def saffra():
    """White domes with blue and gold about a pool that holds the sky, a bazaar under cloths of every colour."""
    T = "town/saffra/"; G = "nature/goldsands/"; cx, cz = 900, 20; L = Lay("saffra", cx, cz, 84, seed=23, home=(896, 24)); face = lambda x, z, tx=cx, tz=cz: look(x, z, tx, tz); pool = (937, 62)
    L.put(T + "well", 898.6, 21.2, 40); L.free(cx, cz, 8)
    # the palace looks over the pool, a minaret at its shoulder
    L.put(T + "palace", 943, 17, 4, s=1.25, door=0); p = L.frame(943, 17, 4); p.put(T + "minaret", -14.5, -2, 0, s=1.15); p.put(T + "minaret", 15.0, -3, 0, s=.95); p.spot("scholar", -4.4, 11.4, -20); p.put("props/book_stand_a", -6.0, 10.8, 0); p.put(T + "cushions", 5.8, 11.0, 0); [p.put(T + "lamp", s * 9.0, 10.8, 0) for s in (-1, 1)]; [p.put(T + "pots", s * 3.4, 9.6, 0) for s in (-1, 1)]
    for a in range(0, 360, 12):      # the rim of the pool where the town touches it
        x, z = polar(*pool, 40, a); r = next((q / 4 for q in range(40, 180) if not wet(*polar(*pool, q / 4, a))), 40); x, z = polar(*pool, r + 1.4, a)
        if 185 < a < 325 and not L.near(x, z, 1.4) and abs(high(x, z) - 30) < 1.2: L.put(T + "pool_rim", x, z, look(x, z, *pool), y=-.05)
    L.spot("pool", 914.6, 40.2, 60); L.put(T + "cushions", 917.4, 37.2, 40) if 0 else None
    # the bazaar along the road from the west
    f = L.frame(880, 26.4, 14.5 + 180); f.put(T + "bazaar", 0, 0, 0); f.spot("market", 1.6, 5.0, 0); f2 = L.frame(872.5, 2.6, 14.5); f2.put(T + "bazaar", 0, 0, 0)
    for k, (x, z, y) in enumerate(((889.6, 9.6, 30), (893.4, 6.6, 40), (913.4, 24.6, -80), (907.4, 34.0, -100))): L.put(T + ("stall_a" if k % 2 else "stall_b"), x, z, y)
    L.spot("seller", *L.frame(893.4, 6.6, 40).at(0, -1.5), 40, behind=True); L.put(T + "pots", 887.4, 8.4); L.put(T + "pots", 912.4, 27.2, 60); L.put(T + "pots", 906.6, 36.6, 20)
    # houses under domes, stair by stair about the lanes
    for m, x, z, y in (("a", 886, -8, 20), ("b", 902, -12, 5), ("c", 871, -14, 25), ("a", 917, -18, -30), ("c", 860, 30, 160), ("b", 868, 42, 175), ("a", 884, 44, 170), ("c", 896, 52, 100), ("b", 886, 60, 120), ("c", 955, -8, -60), ("a", 928, -34, 40), ("b", 894, -30, 10), ("c", 912, -36, 0)):
        L.put(T + "dome_house_" + m, x, z, y); q = L.frame(x, z, y); q.put(T + "pots", (-1 if int(x) % 2 else 1) * 3.0, 4.6, x * 9); q.put(T + "awning", 1.8 if m == "b" else -2.0, 4.1, 0, y=3.0, s=.62, clear=False) if m != "c" else None
    q = L.frame(886, -8, 20); q.spot("trainer_magician", 1.8, 6.4, 0); q.put("props/orb", 3.4, 6.0); q.put("props/rug_a", 1.8, 6.6, 0, clear=False); q.put("props/book_stand_a", .2, 5.6, 10)
    q = L.frame(884, 44, 170); q.spot("inn", -.6, 5.8, 0); q.put(T + "cushions", 3.8, 6.6, 0); q.put(T + "tent_b", 8.4, 6.6, 0); q.put("town/aurenhal/sign_c", 2.6, 4.2, 0, y=2.6, clear=False)
    q = L.frame(917, -18, -30); q.put("props/forge", 5.8, 3.0, -10); q.put("props/anvil_a", 5.4, 6.0, 70); q.put("props/weapon_rack_a", 7.8, 5.0, -50); q.spot("smith", 4.2, 6.6, 0)
    y = yard(L, 860, 17.6, 100, 2) if 0 else yard(L, 902.5, 66, -60, 2); y.spot("trainer_warrior", 0, 1.6, 0)
    L.spot("well", 896.0, 24.6, 200); g = gate_on(L, T + "gate", "aurenhal-saffra", 48, say="Saffra"); g2 = gate_on(L, T + "gate", "saffra-gullsrest", 60, say="Saffra"); g3 = gate_on(L, T + "gate", "saffra-stiltmere", 25, say="Saffra"); g3.spot("gate", 3.6, -4.4, 180) if g3 else None
    ring(L, T + "wall", 8, 903, 12, 58, 148, 330, 1.4, .55)
    for x, z, y in ((845, -2 + 28, 60), (850, 40, 100), (846, 17.4, 90)): L.put(T + "tent_" + "abc"[int(x) % 3], x, z, y) if not L.near(x, z, 2.4) else None
    L.spot("waystone", 911.2, 14.6, 300) if 0 else L.spot("waystone", 888.4, 24.0 - 6.2 + 14.4, 60); L.free(888.4, 32.2, 3.6); L.put("props/quest_board", 906.8, 10.0 - 1.8, 0) if not L.near(906.8, 8.2, 1.2) else L.put("props/quest_board", 903.2, 7.8, 190); signpost(L, 906.4, 26.6, ["aurenhal", "gullsrest", "stiltmere"])
    for n in ("aurenhal-saffra", "saffra-gullsrest", "saffra-stiltmere"): R = road(n, (cx, cz, 80)); lamps(L, R if math.hypot(R[0][0] - cx, R[0][1] - cz) < 9 else R[::-1], 14, 4.0, T + "lamp", 11)
    for x, z in ((890, 14), (884, 12.6), (878, 10.6)): L.put("props/bunting", x, z, 75, y=6.8, s=1.8, clear=False, solid="no")
    S = Square(L); S.tell("tea", -6, -4); S.tell("spices", 9, -7); S.tell("rugs", 5, -4); S.tell("fruit", -13, -4); S.tell("chess", 10, 1); S.tell("unload", 0, -14); S.tell("tea", 12, 10); S.tell("crates_cat", -14, 5); S.tell("tubs", -4, -8); S.tell("rugs", -2, 13); S.tell("tubs", 6, 1)
    S.beds(T + "lamp", "props/flower_tub_a", 16); S.edges(EDGE["saffra"], 50); S.wide()
    d = lambda x, z: math.hypot(x - cx, z - cz); w = lambda x, z: math.hypot(x - pool[0], z - pool[1]); L.strew([G + "palm_a", G + "palm_b", G + "palm_c"], 26, lambda x, z: w(x, z) < 42, 2.0); L.strew([G + "palm_a", G + "palm_b", G + "palm_c"], 20, lambda x, z: 12 < d(x, z) < 64, 2.2, s=(.75, 1.05)); L.strew([G + "papyrus_a", "nature/crownlands/flowerbed_a", "nature/crownlands/rosebush_a", G + "papyrus_a"], 40, lambda x, z: 26 < w(x, z) < 38, .8); L.strew([T + "pots", "props/basket_a", "props/crate_a", "props/rug_a"], 26, lambda x, z: 10 < d(x, z) < 52, .8); L.strew([G + "cactus_a", G + "cactus_b", G + "rock_a", G + "rock_b"], 20, lambda x, z: 46 < d(x, z) < 82, 1.4)
    stalls(L, tailor=(880.4, 10.2, 15), scribe=(870.4, 24.2, 105))
    return L.done()


def stiltmere():
    """Houses that wade: decks and walks over still water, a sunken shrine in their midst, lanterns whose light stands twice."""
    T = "town/stiltmere/"; M = "nature/mistveil/"; cx, cz = 880, 940; UP = 1.0; Y = UP; TOPY = UP + 1.2; L = Lay("stiltmere", cx, cz, 88, seed=24, home=(886.3, 870.6), roads_=False)
    def walk(a, b, lamp=0, hold=True, ends=(0, 0)):
        """Boards from a to b, a lamp on every so manyeth piece."""
        L.run(T + "walkway", [a, b], 6, Y=Y, clear=hold)
        if lamp:
            n = max(1, round(math.hypot(b[0] - a[0], b[1] - a[1]) / 6)); yaw = look(*a, *b)
            for k in range(0, n, lamp): t = (k + .5) / n; L.frame(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, yaw).put(T + "lamp", 1.3, 0, -90, Y=Y - .3 + .0, clear=False, solid="no")
    def deck(x, z, yaw=0): L.put(T + "deck", x, z, yaw, Y=Y)
    for i in range(3):
        for j in range(3): deck(872 + 8 * i, 932 + 8 * j)
    L.put(T + "lizard_totem", 887.8, 937.2, 215, Y=TOPY, s=1.1); [L.put(T + "lamp", x, z, look(x, z, 880, 940), Y=TOPY) for x, z in ((868.6, 928.6), (891.4, 928.6), (868.6, 951.4), (891.4, 951.4))]; [L.put("props/bench_a", x, z, look(x, z, 880, 940), Y=TOPY) for x, z in ((875, 929.4), (869.4, 945), (890.6, 935))]
    # the walks to the three shores, and the steps of boards down to the land
    def shore(name, a):
        R = road(name); R = R if math.hypot(R[0][0] - cx, R[0][1] - cz) < math.hypot(R[-1][0] - cx, R[-1][1] - cz) else R[::-1]; P = [p for p in R if math.hypot(p[0] - cx, p[1] - cz) > a[2]]; e = next(k for k, p in enumerate(P) if high(*p) > .15); pts = [a[:2]] + P[:e + 1:2]
        if pts[-1] != P[e]: pts.append(P[e])
        for p, q in zip(pts, pts[1:]): walk(p, q, 2)
        x, z = pts[-1]; u = np.array(P[e + 2]) - np.array(P[e]); u /= np.hypot(*u); g = high(x + u[0] * 9, z + u[1] * 9); k = 0; y = TOPY; at = np.array([x, z], float)
        for p in pts[1:]: L.put(T + "walkway_corner", *p, look(*p, *(p[0] + u[0], p[1] + u[1])), Y=Y + .01, s=1.0, clear=False)
        while y > high(*at) + .3 and k < 14: at = at + u * (1.3 if k == 0 else 1.2); y -= .27; k += 1; L.put(T + "walkway", *at, look(0, 0, *u) + 90, Y=y - 1.2, sx=1.0, clear=False) if 0 else L.put(T + "walkway_corner", *at, look(0, 0, *u), Y=y - 1.2, clear=False)
        return at, u
    n_, u1 = shore("saffra-stiltmere", (882.2, 928, 13)); w_, u2 = shore("stiltmere-millbrook", (868, 946, 15)); e_, u3 = shore("graves", (892, 936, 14))
    # houses on their own decks beside the walks, with a board across to each
    def house(m, x, z, tx, tz, name=None, words=()):
        """A house at x, z whose door looks to tx, tz, a point on a deck or walk."""
        yaw = look(x, z, tx, tz); L.put(T + m, x, z, yaw); f = L.frame(x, z, yaw); d = math.hypot(tx - x, tz - z); (d > 4.4) and walk(f.at(0, 3.2), (tx, tz)); f.put(T + "lamp", 3.0, 3.0, 0, Y=2.4) if name else None
        if name: f.spot(name, 1.2, 2.9, 0, Y=2.4)
        f.put(["props/barrel_a", "props/pot_a", "props/basket_a"][int(abs(x)) % 3], -2.9, 2.7, 0, Y=2.4, clear=False); return f
    f = house("stilt_house_c", 902.5, 927.5, 893, 935.4, "inn"); house("stilt_house_a", 858.5, 929.5, 867.4, 934.6, "trainer_warrior"); f = house("stilt_house_b", 897, 955.5, 891, 949, "seller"); f.put("props/crate_a", 2.6, 1.9 + 1.0, 10, Y=2.4) if 0 else None
    house("stilt_house_b", 876, 963.5, 877, 952.6); house("stilt_house_a", 857, 960, 859, 951.4); house("stilt_house_c", 844, 948, 850, 956.6); house("stilt_house_a", 893, 911, 884.6, 912.6); house("stilt_house_b", 874, 903, 884, 900.4); house("stilt_house_c", 914, 938.6, 911, 929.4); house("stilt_house_b", 872, 917, 883.4, 919)
    # the smith on a deck of his own, the ferry's jetty, boats, the witch's hut that stands on its own feet, the shrine that came up with the water
    walk((888, 951.4), (888, 962.8), 1); deck(888, 966.4); L.put("props/forge", 889.8, 968.0, 200, Y=TOPY); L.put("props/anvil_a", 887.4, 966.4, 30, Y=TOPY); L.put("props/weapon_rack_a", 885.2, 969.2, 160, Y=TOPY); L.spot("smith", 886.2, 965.4, 200, Y=TOPY)
    walk((892.6, 943), (912, 947.4), 2); walk((912, 947.4), (924, 952), 2); deck(927.6, 953.4, -20); L.spot("ferry", 926.4, 952.0, 60, Y=TOPY); L.spot("dock", 910, 947.0, -20, Y=TOPY); L.put(T + "boat", 932.8, 957, 70, Y=0, bob=.08); L.put("props/crate_b", 929.8, 955.6, 20, Y=TOPY); L.put("props/barrel_b", 930.2, 954.2, 0, Y=TOPY); L.put(T + "net_rack", 925.2, 956.4, 70, Y=TOPY)
    for x, z, y in ((872.6, 957.2, 80), (900, 944.6 + 6.4, 20), (863.6, 939.4, 5), (907.2, 921, 130), (852.4, 965.6, 40)): L.put(T + "boat", x, z, y, Y=0, bob=.07)
    L.put(T + "witch_hut", 905.5, 903, 215, Y=-.2); walk((885, 905.2), (897.6, 902.6)); L.spot("trainer_magician", 896.4, 902.8, 90, Y=TOPY); L.put("props/cauldron_a", 898.2, 901.9, 0, Y=TOPY, clear=False, solid="no") if 0 else None; L.put("props/orb", 895.0, 901.8 + 1.9, 0, Y=TOPY, solid="no", clear=False)
    L.put(T + "shrine", 853, 911.5, 45, Y=.72); walk((868.4, 928.4), (855.9, 914.4), 1); L.spot("lanterns", 861.8, 921.0, 45, Y=TOPY); L.goals.append((855.2, 913.7, 2.2, "the shrine"))
    L.spot("square", 875.2, 935.6, 40, Y=TOPY); L.spot("waystone", 885.6, 944.8, 220, Y=TOPY); L.free(885.6, 944.8, 3.2); L.put("props/quest_board", 879.6, 929.2, 0, Y=TOPY)
    x, z = n_ + u1 * 2.5; signpost(L, x + 2.8, z, ["saffra", "stiltmere", "millbrook"])
    for k, (x, z) in enumerate(((869, 953.4), (893.6, 929.4), (883, 925.0), (861, 941.6))): L.put(T + "net_rack" if k % 2 else "props/fish_rack_a", x, z, 40 * k, Y=TOPY) if abs(x - 880) < 11.6 and abs(z - 940) < 11.6 else None
    S = Square(L, Y=TOPY); S.floor = lambda x, z: abs(x - cx) < 11.4 and abs(z - cz) < 11.4
    for a, b in (((882.2, 926), (884, 936)), ((868, 946), (876, 944)), ((892, 936), (884, 938)), ((888, 951.4), (884, 946)), ((892.6, 943), (885, 941)), ((868.4, 928.4), (875, 935)), ((897, 949), (889, 946)), ((859, 951.4), (872, 948)), ((867.4, 934.6), (873, 936)), ((877, 952.6), (878, 946))): S.low.append((*a, *b, 1.9))
    S.tell("marsh_boat", 6, -7); S.tell("chess", -6.5, 1.5); S.tell("table", -8, -6); S.tell("crates_cat", .7, -3.4); S.tell("fruit", 0, -8); S.tell("tubs", -3, 8); S.tell("tubs", 10, 9, within=10); S.tell("rugs", -8, 9.5, within=9, parts=[("props/rug_a", 0, 0, 90, {}), ("props/pot_b", -1.3, -.4, 0, {}), ("props/cat_a", .2, .1, 0, dict(y=.05)), ("props/basket_a", 1.3, .3, 0, {})]); S.tell("light", 8.6, 9.0, parts=[("props/barrel_a", 0, 0, 0, {}), ("props/barrel_b", .9, .1, 0, {}), ("props/cups", 0, 0, 0, dict(y=.96))]); S.beds(T + "lamp", "props/flower_tub_b", 17, 2); S.wide()
    d = lambda x, z: math.hypot(x - cx, z - cz); depth = lambda x, z: wet(x, z) and high(x, z) > -1.2
    L.strew([M + "willow_a", M + "willow_b", M + "willow_c"], 14, lambda x, z: 26 < d(x, z) < 86 and -1.2 < high(x, z), 4.6, dry=False, s=(.8, 1.15)); L.strew([M + "cattail_a", M + "reeds_a", M + "cattail_a"], 90, lambda x, z: 16 < d(x, z) < 86 and -1.2 < high(x, z) < .5, 1.2, dry=False); L.strew(["nature/crownlands/lily_a", "nature/moonwhisper/lily_a"], 70, lambda x, z: 14 < d(x, z) < 80 and depth(x, z), .8, dry=False, solid="no") if 0 else None
    for k in range(900):
        if sum(t["m"].endswith("lily_a") for t in L.things) >= 80: break
        x, z = cx + (L.g.random() * 2 - 1) * 80, cz + (L.g.random() * 2 - 1) * 80
        if wet(x, z) and not L.near(x, z, .9): L.put(["nature/crownlands/lily_a", "nature/moonwhisper/lily_a"][k % 2], x, z, k * 40, Y=.02, clear=False, solid="no")
    L.things = [t for t in L.things if not (math.hypot(t["x"] - 873.6, t["z"] - 941.6) < 2.1 and t["m"].startswith("props/"))]; stalls(L, tailor=(874.6, 948.8, 105), scribe=(872.7, 941.4, 100), Y=TOPY)      # where the game of chess stood: the boards have no other room
    return L.done()


def emberhall():
    """A hall like a ship turned over, its door wide and gold with fire, longhouses about it in the snow, a ring of logs against the wind."""
    T = "town/emberhall/"; F = "nature/frostfang/"; cx, cz = -840, -830; L = Lay("emberhall", cx, cz, 82, seed=25, home=(-836, -826)); L.paths = True; face = lambda x, z, tx=cx, tz=cz: look(x, z, tx, tz)
    L.put(T + "great_hall", -866, -822 + 0, 80) if 0 else None
    hx, hz = -816, -851; hy = look(hx, hz, -834, -826); L.put(T + "great_hall", hx, hz, hy); h = L.frame(hx, hz, hy); h.spot("hall", 3.2, 11.0, 0); h.put(T + "totem", -4.6, 11.4, 0); h.put(T + "totem", 5.6, 11.4, 0) ; h.put(T + "giant_table", 0, 0, 0, s=.01) if 0 else None; [h.put(T + "brazier", s * 8.4, 10.0) for s in (-1, 1)]; h.put("props/rug_a", 0, 3.6, 90, Y=high(hx, hz) + .4, clear=False); L.goals.append((*h.at(0, 3.4), high(hx, hz) + .4, "inside the hall"))
    # the fire of all, benches about it
    fx, fz = -848.5, -821.0; L.put("town/hearthglade/fireplace", fx, fz, 0, s=1.35); L.free(fx, fz, 4)
    for a in (200, 250, 110, 160): x, z = polar(fx, fz, 5.8, a); L.put("town/hearthglade/log_bench", x, z, face(x, z, fx, fz))
    L.spot("fire", *polar(fx, fz, 4.4, 60), face(*polar(fx, fz, 4.4, 60), fx, fz)); L.spot("bench", *polar(fx, fz, 7.6, 305), face(*polar(fx, fz, 7.6, 305), fx, fz))
    for m, x, z, y in (("a", -871, -812, 95), ("b", -868, -852, 60), ("a", -823, -782, 262), ("b", -858, -795, 165), ("a", -878, -829, 85), ("b", -867, -874, 40), ("a", -799, -826, 260)):
        if m: L.put(T + "longhouse_" + m, x, z, y); q = L.frame(x, z, y); q.put(T + "fur_rack", 6.0, 6.0, 10); q.put("props/woodpile_a", -7.0, 5.8, 0); q.put(T + "lamp", 1.2 if m == "a" else -1.6, 6.4, 0); q.put(T + "sled", 4.0 if int(x) % 2 else -4.6, 7.4, 60)
    q = L.frame(-868, -852, 60); q.spot("inn", 1.5, 6.6, 0); q.put("props/barrel_a", 4.0, 5.4); q.put("props/barrel_a", 4.2, 6.4); q.put("town/aurenhal/sign_c", 3.0, 4.9, 0, y=2.9, clear=False)
    q = L.frame(-871, -812, 95); q.spot("seller", -5.0, 8.4, 0); q.put("town/millbrook/stall_a", -5.0, 10.4 - .8, 0) if 0 else None; q.put("town/aurenhal/stall_b", -4.6, 9.8, 0) if 0 else None
    sm = L.frame(-831.5, -803.5, 200); sm.put("props/forge", 0, -1.4, 0); sm.put("props/anvil_a", .2, 1.6, 40); sm.put("props/weapon_rack_a", 3.0, 0, -30); sm.put("props/barrel_b", -2.4, .8); sm.put("props/awning", 0, -.2, 0, y=3.1, s=1.2, clear=False); sm.spot("smith", -1.2, 1.8, 0)
    yard(L, -806, -812, 235, 3).spot("trainer_warrior", 0, 1.6, 0)
    m = L.frame(-857, -838.5, 60); m.put(F + "iceshard_b", -2.8, -1.4); m.put(F + "iceshard_a", 2.8, -1.0); m.put("props/orb", 1.9, .6); m.put("props/book_stand_a", -1.8, .8, 10); m.spot("trainer_magician", 0, 1.0, 0)
    ring(L, T + "palisade", 5, cx, cz, 60, 0, 360, 1.6, .75)
    for n in ("anvilrest-emberhall", "emberhall-lastlight"): g = gate_on(L, T + "gate", n, 60.5); (g.spot("gate", 3.0, -4.4, 180) if n[0] == "a" else None); [g.put(T + "watchtower", s * 7.4, -3.4, 0) for s in (-1, 1) if (s > 0) == (n[0] == "a")]
    for n in ("yeti", "mirror"): g = gate_on(L, T + "gate", n, 60.5, s=.9); g.put(T + "brazier", 5.0, 2.4); g.put("props/skull_pike_a", -4.6, 2.6)
    L.spot("waystone", -833, -817.0, 200) if 0 else L.spot("waystone", -826.0, -823.0, 230); L.free(-826, -823, 3.6); L.put("props/quest_board", -836.6, -842.6, 20) if not L.near(-836.6, -842.6, 1.) else L.put("props/quest_board", -834.0, -845.0, 30); signpost(L, -831.6, -829.8, ["lastlight", "anvilrest", ("The Yeti's Den", -860, -1100)])
    for n in ("anvilrest-emberhall", "emberhall-lastlight", "yeti", "mirror"): R = road(n, (cx, cz, 58)); lamps(L, R if math.hypot(R[0][0] - cx, R[0][1] - cz) < 9 else R[::-1], 15, 4.0, T + "lamp", 14)
    S = Square(L); S.tell("snowfolk", 6, -6); S.tell("broth", -6, -4); S.tell("sleds", 0, -10); S.tell("table", 10, -4); S.tell("chess", -11, -4); S.tell("unload", -6, -15); S.tell("crates_cat", 14, -2); S.tell("snowfolk", -14, 14, parts=[p for p in STORIES["snowfolk"][1:4]]); S.tell("warm", 0, 19, within=10, parts=[("town/emberhall/brazier", 0, 0, 0, dict(s=.8))] + STORIES["warm"][1:])
    [S.tell("light", x, z, parts=[("props/snow_lantern", 0, 0, 0, {})], within=3) for x, z in ((-3, -6), (3, -7), (-8, 1), (9, 3), (-3, 4), (4, 6))]; S.edges(EDGE["emberhall"], 40); S.wide()
    d = lambda x, z: math.hypot(x - cx, z - cz); L.strew([F + "fir_a", F + "fir_b", F + "fir_c"], 34, lambda x, z: 63 < d(x, z) < 81, 2.6); L.strew([F + "fir_a", F + "fir_b"], 9, lambda x, z: 30 < d(x, z) < 57, 2.8, s=(.6, .85)); L.strew([F + "snowdrift_a", F + "snowdrift_b"], 34, lambda x, z: 16 < d(x, z) < 80, 2.0, s=(.7, 1.2)); L.strew([F + "rock_a", F + "rock_b", F + "iceshard_b", F + "iceshard_c"], 22, lambda x, z: 40 < d(x, z) < 80, 1.3); L.strew(["props/barrel_a", "props/crate_b", "props/sack_a", "props/woodpile_a", T + "sled"], 22, lambda x, z: 14 < d(x, z) < 54, 1.0)
    stalls(L, tailor=(-818, -809, 225), scribe=(-818, -830, 270))
    return L.done()


def gullsrest():
    """A white light on the point above red roofs, a quay with a ship in, nets, gulls' poles, the smell of tar."""
    T = "town/gullsrest/"; C = "nature/stormcoast/"; cx, cz = 860, -840; L = Lay("gullsrest", cx, cz, 84, seed=26, home=(858, -832)); L.paths = True; face = lambda x, z, tx=cx, tz=cz: look(x, z, tx, tz)
    edge = lambda z: next((x / 4 for x in range(4 * 868, 4 * 925) if high(x / 4, z) < 2.7), None)
    E = {z: edge(z) for z in range(-900, -780, 4)}; print("   the quay's edge:", {k: v for k, v in list(E.items())[::3]})
    qz = [z for z in range(-876, -811, 8)]; ex = min(E[z] for z in E if E[z] and -880 < z < -812) - .6; 
    for z in qz: L.put(T + "quay", (edge(z) or ex) - 1.0, z, 90, Y=3.62 - 2.5)
    q = lambda z: (edge(z) or ex) + .4
    # jetties out into the harbour, the ship at the longer one
    J = [(-856, 4), (-828, 3)]
    for z, n in J:
        x0 = q(z) + .2
        for k in range(n): L.put(T + "jetty", x0 + 4 + 8 * k, z, 0, Y=3.6); L.put("props/lamp_a", x0 + 2 + 8 * k, z + 1.0, 180, Y=3.6, clear=False, solid="no") if k % 2 else None
        L.goals.append((x0 + 8 * n - 2, z, 3.6, "the end of the jetty")); L.put(T + "bollard", x0 + 8 * n - 1, z + 1.0, 0, Y=3.6, clear=False, solid="no")
    x0 = q(-856); L.put(T + "ship", x0 + 19, -849.6, 90, Y=.25, bob=.12, clear=False); L.spot("dock", x0 + 5, -856, 90, Y=3.6)
    for x, z, y in ((x0 + 9, -834.6, 85), (x0 + 16, -823.8, 100), (x0 + 14, -872, 20), (x0 + 13, -862.6, 95)): L.put(T + ("boat_a" if int(x + z) % 2 else "boat_b"), x, z, y, Y=.05, bob=.09)
    # out of the water again (Ross swam here for ninety seconds): steps down the quay, by the light's pier, between the jetties and in the south, and at the end of each jetty; two lamps on painted posts tell them from the water; they reach a little into the wall: in a slit between he got stuck
    for x, z, y in ((888.7, -817.9, 180), (884.7, -840.6, 0), (890.7, -865.6, 180)): L.put(T + "sea_stair", x, z, y, Y=3.62, clear=False)
    for x, z, y in ((908.4, -858.2, 90), (898.6, -830.2, 90)): L.put(T + "jetty_stair", x, z, y, Y=3.6, clear=False)
    L.put(T + "crane", q(-842) - 4.6, -842, 90); L.spot("harbour", q(-850) - 6.4, -851.6, 250); goods(L, q(-847) - 5.0, -847.5, 7, 1.8); goods(L, q(-864) - 5.2, -864, 7, 1.8); L.put(T + "net_rack", q(-870) - 5, -870, 90); L.put("props/fish_rack_a", q(-820) - 5, -820, 90); L.put(T + "net_rack", q(-816) - 6, -815.4, 80)
    # the light on the point
    best = max(((x, z) for x in range(872, 912, 2) for z in range(-812, -770, 2) if all(3.0 < high(x + a, z + b) < 9 and abs(high(x + a, z + b) - high(x, z)) < 1.0 and not wet(x + a, z + b) for a in (-7, 0, 7) for b in (-7, 0, 7)) and not L.near(x, z, 8)), key=lambda p: p[0] + .3 * p[1], default=(884, -801)); lx, lz = best; ly = high(lx, lz); print("   the light at", best, ly)
    L.put(T + "lighthouse", lx, lz, face(lx, lz), s=1.15); L.put(T + "lighthouse_light", lx, lz, 0, Y=ly + 28.5 * 1.15, s=1.15, clear=False, spin=["y", .55], beam=1); f = L.frame(lx, lz, face(lx, lz)); f.spot("lighthouse", 2.2, 8.8, 0); f.put("props/barrel_a", -3.4, 7.6); f.put("props/bench_a", 5.2, 8.2, 0); f.put("props/lamp_a", -1.8, 9.6, 0)
    L.put(T + "inn", 845.4, -837.6, 92)
    # houses in rows that look to the water
    for m, x, z, y in (("a", 868, -858.0, 95), ("b", 868.4, -870, 80), ("c", 853, -864, 40), ("b", 846, -874, 20), ("a", 836, -858 + 3, 60), ("c", 832, -843, 95), ("a", 826, -829, 120), ("b", 843, -806 + 0, 130), ("a", 878, -812 + 1, 170), ("c", 863.4 + 12, -826.4, 90), ("b", 820, -851, 80), ("c", 858, -884, 10), ("b", 834, -872 + 2, 30), ("a", 868, -885, 40)):
        if L.near(x, z, 3.4) or abs(high(x, z) - 3.6) > .7: continue
        L.put(T + "house_" + m, x, z, y); f = L.frame(x, z, y); f.put(["props/barrel_b", "props/crate_a", "props/pot_a"][int(x) % 3], -3.4 if m != "a" else 3.0, 4.5); f.put([T + "net_rack", "props/laundry", "props/bench_a"][int(z) % 3], 5.6, 3.0, 40)
    t = next(t for t in L.things if t["m"] == T + "inn"); f = L.frame(t["x"], t["z"], deg(t["yaw"])); f.spot("inn", 2.4, 8.8, 0); f.put("props/table_a", -4.6, 8.6, 10); f.put("props/stool_a", -5.4, 9.6); f.put("props/stool_a", -3.8, 9.7); f.put("town/aurenhal/sign_c", 2.2, 5.0, 0, y=3.3, clear=False)
    L.put(T + "boathouse", 877.5, -893, 60) if not L.near(877.5, -893, 5) and abs(high(877.5, -893) - 3.6) < 1 else None
    L.put("town/millbrook/stall_a", 869.6, -838.4 + 1, -80); L.spot("seller", *L.frame(869.6, -837.4, -80).at(0, -1.5), -80, behind=True); L.put("town/millbrook/stall_b", 868.8, -846.4, -60)
    s = L.frame(849.5, -835 + 17.0, 170) if 0 else L.frame(864.8, -820.6 + 0, 200); s = L.frame(876.0, -834.6, 270) if L.near(864.8, -820.6, 2.4) else s; s.put("props/forge", 0, -1.4, 0); s.put("props/anvil_a", .4, 1.6, 40); s.put("props/weapon_rack_a", 2.8, .2, -30); s.spot("smith", -1.2, 1.6, 0)
    yard(L, 829.6, -815, 60, 2).spot("trainer_warrior", 0, 1.6, 0); m = L.frame(836.6, -822.4, 100); m.put("props/orb", 1.7, .2); m.put("props/book_stand_a", -1.7, .4, 10); m.put(C + "shell_b", -.2, -1.8, 20); m.spot("trainer_magician", 0, .8, 0)
    b = (887, -884); w = [(x, z) for x in range(884, 900, 2) for z in range(-906, -880, 2) if .5 < high(x, z) < 3.4 and not wet(x, z)]; print("   beach:", w[:4], len(w)); bx, bz = w[len(w) // 2] if w else (838, -826); L.spot("beach", bx, bz, 60); L.put("props/rowboat", bx + 3, bz - 4, 100) if w else None; L.put("props/campfire_a", bx - 2.6, bz - 2.2) if w else None
    L.spot("waystone", 852.6, -843.2, 60) if 0 else L.spot("waystone", 863.4 + 1.6, -830.4 - .4, 200); L.free(865, -830.8, 3.4); L.put("props/quest_board", 866.6, -843.2, -60) if not L.near(866.6, -843.2, 1) else None; signpost(L, 853.4, -836.2 + 0, ["lastlight", "saffra", ("The Screaming Cliffs", 800, -1000)])
    for n in ("saffra-gullsrest", "lastlight-gullsrest", "scream"): R = road(n, (cx, cz, 76)); lamps(L, R if math.hypot(R[0][0] - cx, R[0][1] - cz) < 9 else R[::-1], 15, 4.0, T + "lamp", 12)
    for z in range(-874, -812, 15): L.near(q(z) - 4.2, z + 3, .4) or L.put(T + "lamp", q(z) - 4.2, z + 3, 90)
    S = Square(L); S.tell("nets", 4, -9); S.tell("boat_mended", -7, -9); S.tell("table", 5, 1); S.tell("chess", -10, 10); S.tell("crates_cat", 3, -15); S.tell("unload", 12, -11); S.tell("fruit", -3, 14); S.tell("tubs", -5, -4); S.tell("tubs", 8, 6)
    S.beds(T + "lamp", "props/flower_tub_b", 18); S.edges(EDGE["gullsrest"], 60); S.wide()
    ring(L, T + "wall", 8, 846, -840, 48, 100, 262, 1.6, .5); d = lambda x, z: math.hypot(x - cx, z - cz); L.strew([C + "windpine_a", C + "windpine_b", C + "windpine_c"], 26, lambda x, z: 24 < d(x, z) < 82 and x < 880, 2.8); L.strew([C + "rock_a", C + "rock_b", C + "driftwood_a", C + "driftwood_b", C + "shell_a"], 36, lambda x, z: 20 < d(x, z) < 82, 1.1); L.strew(["nature/crownlands/flowerbed_b", "nature/sunblossom/bush_b", "nature/crownlands/rosebush_b"], 26, lambda x, z: 12 < d(x, z) < 60 and x < 872, 1.0, s=(.6, .9))
    stalls(L, tailor=(859, -814.8, 135), scribe=(870, -803.8, 180))
    return L.done()


def lastlight():
    """A camp on the edge of the night: three shards of the Zite in a ring of tents, spikes and fires, and beyond them nothing."""
    T = "town/lastlight/"; E = "nature/evernight/"; cx, cz = 0, -640; L = Lay("lastlight", cx, cz, 78, seed=27, home=(2, -632)); L.paths = True; face = lambda x, z, tx=cx, tz=cz: look(x, z, tx, tz); at = lambda r, a: polar(cx, cz, r, a)
    L.put(T + "shard", 1.5, -652.5, 0, s=1.9); L.free(1.5, -652.5, 7); L.put(T + "shard", -19, -631.0, 40, s=1.15); L.put(T + "shard", 21, -632.5, 80, s=1.15); L.spot("shard", 7.4, -647.4, 210)
    L.put(T + "command_tent", -21, -661, face(-21, -661), s=1.35); f = L.frame(-21, -661, face(-21, -661)); f.spot("command", -1.8, 8.4, 0); [f.put(T + "banner", s * 4.6, 6.8, 0) for s in (-1, 1)]; f.put("props/table_a", 7.4, 4.6, 30); f.put("props/crate_b", 7.8, 6.2)
    for k, (x, z) in enumerate(((20, -668), (31, -662), (-37, -632), (-38, -620), (-28, -612), (-15, -613), (30, -619), (40, -628), (-2, -611 + 1.5), (39, -640 - 0), (-40, -668))):
        if L.near(x, z, 2.6): continue
        L.put(T + "tent_" + "ab"[k % 2], x, z, face(x, z) + (k % 3 - 1) * 12); q = L.frame(x, z, face(x, z)); q.put(["props/crate_a", "props/barrel_a", "props/sack_a"][k % 3], 3.4, 1.2); q.put("props/weapon_rack_a" if k % 3 == 1 else "props/woodpile_a", -3.6, .6, 80)
    q = L.frame(30, -619, face(30, -619)); q.spot("inn", 1.0, 4.6, 0); q.put("props/cauldron_a", -2.6, 5.0); q.put("props/table_a", 3.8, 5.4, 10); q.put("props/stool_a", 3.0, 6.4); q.put("props/stool_a", 4.6, 6.4)
    s = L.frame(27.5, -650.5 - 4.6, -70); s.put("props/forge", 0, -1.4, 0); s.put("props/anvil_a", .4, 1.6, 40); s.put("props/armour_stand_a", 2.6, .4, -30); s.spot("smith", -1.2, 1.7, 0)
    L.put("props/wagon", -24.5, -622, 60); L.put("town/aurenhal/stall_b", -19.6, -621.6, 40); L.spot("seller", *L.frame(-19.6, -621.6, 40).at(0, -1.5), 40, behind=True); goods(L, -22.6, -617.6, 4)
    yard(L, 21.5, -606, 200, 3).spot("trainer_warrior", 0, 1.6, 0); m = L.frame(-8.6, -626.6, 60) if not L.near(-8.6, -626.6, 2) else L.frame(-11.5, -623.4, 50); m.put("props/orb", 1.8, .2); m.put("props/book_stand_a", -1.8, .3, 10); m.put(E + "shard_a", 0, -2.0); m.spot("trainer_magician", 0, .8, 0); 
    # what holds the night back: barricades and fires in the north, towers, spikes
    for a in (258, 280): L.put(T + "watchtower", *at(47, a), 90 - a)
    for k, a in enumerate(range(188, 353, 9)):
        x, z = at(50 + 1.5 * math.sin(k * 2.2), a)
        if wayside(L, x, z, 1.8) or 262 < a < 276: continue
        L.on(x, z, 1.6) or L.put(T + "barricade", x, z, 90 - a) if k % 4 != 3 else L.put(T + "brazier", x, z, 0, s=1.1)
    L.spot("gate", *at(46, 269), 180); L.spot("edge", *at(45, 214), look(*at(45, 214), *at(80, 214))); [L.put(T + "banner", *at(51.5, a), 180) for a in (263, 275)]
    for a in (28, 152): L.put(T + "watchtower", *at(46, a), 90 - a) if not L.near(*at(46, a), 2.4) else None
    L.spot("waystone", -12, -634 + 1.2 - 14.6, 60) if 0 else L.spot("waystone", 11.6, -633.4, 230); L.free(11.6, -633.4, 3.6); L.put("props/quest_board", -10.4, -650.6, 30); signpost(L, 7.0, -628.0 + 0, ["aurenhal", "emberhall", "gullsrest"]) if not L.near(7.0, -628, .4) else signpost(L, 9.2, -627, ["aurenhal", "emberhall", "gullsrest"])
    for n in ("aurenhal-lastlight", "emberhall-lastlight", "lastlight-gullsrest"): R = road(n, (cx, cz, 72)); lamps(L, R if math.hypot(R[0][0] - cx, R[0][1] - cz) < 9 else R[::-1], 14, 3.8, T + "lamp", 11)
    S = Square(L); S.tell("watchfire", 0, -4, 0); S.tell("vigil", -7, -6); S.tell("map", 7, -3); S.tell("warm", -8, 4); S.tell("tent_out", -15, 5); S.tell("tent_out", 15, 8); S.tell("shards", -9, -1); S.tell("shards", 7.5, 1.5); S.tell("brewer", -13, 11); S.tell("arms", 12, -2); S.tell("unload", -13, -5); S.tell("chess", 9, -11, within=9); S.tell("vigil", 7, -14, parts=STORIES["vigil"][:1] + STORIES["vigil"][3:5]); S.tell("crates_cat", -4, 14); S.tell("table", 14, 12); S.tell("moontubs", -4, 0); S.tell("moontubs", 5.5, -8)
    S.beds(T + "lamp", "props/flower_tub_c", 18); S.edges(EDGE["lastlight"], 120); S.wide()
    d = lambda x, z: math.hypot(x - cx, z - cz); L.strew([E + "moonwood_a", E + "moonwood_b", E + "moonwood_c", E + "deadtree_a"], 20, lambda x, z: 54 < d(x, z) < 77, 4, s=(.75, 1.05)); L.strew([E + "nightrose_a", E + "glowbush_a", E + "nightrose_a"], 70, lambda x, z: 14 < d(x, z) < 76, .9); L.strew([E + "shard_a", E + "shard_b", E + "rock_a", E + "rock_b", E + "thorn_a"], 40, lambda x, z: 40 < d(x, z) < 77, 1.3)
    for k, (a, r) in enumerate(((225, 58), (300, 61), (320, 64), (246, 66), (200, 63))): x, z = at(r, a); L.put(E + "floating_rock_" + "abc"[k % 3], x, z, a, y=7 + 3 * (k % 3), s=.8, bob=.5, clear=False, solid="no")
    stalls(L, tailor=(24.6, -659.4, 330), scribe=(20.6, -638.4, 300))
    return L.done()


if __name__ == "__main__":
    for f in (lanternroot, anvilrest, saffra, stiltmere, emberhall, gullsrest, lastlight):
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]: f()
