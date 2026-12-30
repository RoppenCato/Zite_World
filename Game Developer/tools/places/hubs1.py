"""Hearthglade and Millbrook. Read lay.py and bits.py first. Owner: Chuck.      python tools/places/hubs1.py [hearthglade]"""
from bits import *
from squares import Square, STORIES
from stalls import stalls

SBN = "nature/sunblossom/"
OAKS = [SBN + "oak_a", SBN + "oak_b", SBN + "oak_c"]; BUSH = [SBN + "bush_a", SBN + "bush_b", SBN + "flowerbush_a", SBN + "flowerbush_b"]; ROCK = [SBN + "rock_a", SBN + "rock_b", SBN + "rock_c"]


def hearthglade():
    """A ring of tents about a great fire under two treehouses, a rope bridge between them, lanterns over all: where he wakes, and what he will remember as home."""
    T = "town/hearthglade/"; cx, cz = -60, 1291.5; L = Lay("hearthglade", -60, 1290, 60, seed=3, home=(-57, 1270)); L.paths = True; L.trail([(-67, 1318.5), (-66.4, 1308), (-63.5, 1298), (-61, 1291)], 1.5); L.trail([(-66.5, 1311), (-72, 1309)], 1.1); R = road("hearthglade-millbrook", (-60, 1290, 58))
    L.way(R, 2.6); L.way([(-67, 1318), (-63, 1300), (-61, 1296)], 1.8); L.free(-60, 1291.5, 6.2); at = lambda r, a: polar(cx, cz, r, a); face = lambda x, z: look(x, z, cx, cz)
    L.put(T + "fireplace", cx, cz, 20)
    for a in (20, 62, 118, 160, 205, 335): x, z = at(4.6, a); L.put(T + "log_bench", x, z, face(x, z))
    L.put("props/cauldron_a", cx + 3.2, cz - 6.8, 30); L.put("props/woodpile_a", *at(8.6, 140), 40)
    # the two trees, their stairs and the bridge from deck to deck
    L.put(T + "treehouse_b", -84, 1280.95, -106); L.put(T + "treehouse_b", -84, 1293.65, 74); L.put(T + "treehouse_a", -98, 1276, 70); L.put(T + "rope_bridge", -84, 1287.3, 0, y=5.0, clear=False); L.goals.append((-84, 1287.3, high(-84, 1287.3) + 4.5, "the rope bridge")); L.spot("nest", -84, 1287.3, 0, Y=high(-84, 1287.3) + 4.45)      # the western way goes through between them
    # tents: his own by the south path, the others about the fire
    for k, (r, a) in enumerate(((17.5, 62), (20.5, 82), (18, 212))): x, z = at(r, a); L.put(T + "tent_" + "abab"[k], x, z, face(x, z) + (-12, 8, 10)[k]); goods(L, x + 3.4 * math.cos(rad(a + 70)), z + 3.4 * math.sin(rad(a + 70)), 3, 1.0)
    # the first thing he ever sees (World's start: -67, 1316, he looks north): his own tent open at his left hand, a path of lights that leads to the great fire
    hx, hz = -67, 1316; L.free(hx, hz, 2.2); L.put(T + "tent_a", -73.4, 1317.4, 78); L.put("props/rug_a", -70.6, 1316.6, 80, clear=False); L.put("props/campfire_a", -70.4, 1312.6, 0, s=.7); L.put("props/stool_a", -72.0, 1312.4, 90); L.put("props/basket_a", -72.6, 1314.6, 30); L.put("props/sack_a", -73.4, 1313.9, 60)
    for x, z, a in ((-66.2, 1309.2, 8), (-69.1, 1305.3, 83)): L.put(T + "lantern_string", x, z, a, clear=False)      # none before the eye of him who comes to the fire
    for x, z in ((-69.4, 1307.0), (-61.8, 1307.6), (-68.2, 1300.4)): L.put(SBN + "flowerbush_a", x, z, x * 30, s=.5)
    L.put(T + "bigtent", -40.5, 1285, face(-40.5, 1285)); L.spot("inn", -45.6, 1287.2, -90); L.put("props/table_a", -46.4, 1282.2, 20); L.put("props/stool_a", -47.5, 1281.4); L.put("props/stool_a", -45.4, 1281.0); goods(L, -40, 1291.4, 5)
    # who teaches: steel in the west, wonders in the south-east
    f = yard(L, -78, 1310, -35); f.spot("trainer_warrior", 0, 1.5, 0); L.put(T + "banner", -71.5, 1312.6, 40)
    L.put(T + "bower", -41, 1302.5, face(-41, 1302.5)); L.spot("trainer_magician", -45.4, 1300.4, -120); L.put("props/book_stand_a", -44.6, 1303.6, -130); L.put("props/orb", -42.8, 1299.4); L.put("town/aurenhal/book_ring", -41, 1302.5, 0, y=4.6, s=.55, clear=False, spin=["y", .25], bob=.15)
    # herbs, the trader, the gate
    L.put(T + "herb_rack", -45.4, 1273.6, -65); L.put(T + "herb_rack", -47.8, 1271.0, -40); L.put("props/table_a", -49.6, 1274.8, -35); L.put("props/pot_b", -50.9, 1273.2); L.put("props/pot_a", -51.3, 1274.1); L.spot("herbs", -51.2, 1276.2, -110)
    for k in range(6): L.put([SBN + "flowerbush_a", SBN + "flowerbush_b"][k % 2], -42.2 + 1.5 * (k % 3), 1276.4 + 1.5 * (k // 3), k * 50, s=.55)
    L.put("props/wagon", -73.6, 1267.6, 118); L.put("town/millbrook/stall_b", -69, 1271.6, 115); L.spot("seller", -70.2, 1271.0, 115); goods(L, -72.6, 1273.4, 5)
    gx, gz, ga = next(p for p in along(R[::-1], 1, 0) if p[1] > 1261.2); L.put(T + "gate", gx, gz, ga + 180, say="Hearthglade"); L.spot("gate", gx - 3.4 + .3, gz + 2.6, 150); L.put(T + "banner", gx + 4.4, gz + .8, 180); L.put("props/quest_board", gx + 4.0, gz + 6.4, -62); L.put("props/brazier_a", gx - 4.6, gz + 1.2)
    ring = lambda a0, a1, r=31.5: [polar(-60, 1290, r + 1.1 * math.sin(a * .11), a) for a in np.arange(a0, a1 + .1, 7.4)]
    L.run(T + "palisade", [(gx - 3.9, gz)] + ring(208, 262)[::-1], 4); L.run(T + "palisade", [(gx + 3.9, gz)] + ring(290, 352), 4)
    L.spot("waystone", -66.5, 1279.4, 60); L.free(-66.5, 1279.4, 3.6)
    signpost(L, gx + 5.6, gz - 5.2, ["millbrook", "aurenhal"])
    # lanterns over the way to the fire and round it
    for r, a in ((11.5, 300), (12.5, 340), (12, 20), (14.5, 55), (12, 150), (11.5, 190)): x, z = at(r, a); L.put(T + "lantern_string", x, z, face(x, z), clear=False)      # none at 235: there he comes out of the waystone
    L.spot("lanterns", *at(9.5, 45), 200); L.spot("fire", *at(6.4, 232), 55); L.spot("stream", -89, 1312, 210); L.put("props/basket_a", -90.2, 1311); L.put("props/fish_rack_a", -92.5, 1308.5, 60)
    L.put(T + "totem", -49, 1319, 205); L.put(T + "totem", -76.5, 1323, 160); L.put("props/laundry", -50.4, 1313.4, 70); L.put("props/hay_a", -70, 1262.8, 0, s=1.1) if False else None; L.put("props/woodpile_a", -94, 1289.6, 90); L.put("props/woodpile_a", -94.2, 1292.6, 84); L.put("props/cart_a", -36, 1296, 60)
    # the wood comes in: oaks between and behind, bushes and flowers at their feet
    d = lambda x, z: math.hypot(x + 60, z - 1290); L.strew(OAKS + [SBN + "blossom_a"], 22, lambda x, z: 34 < d(x, z) < 57, 3.4, s=(.9, 1.25)); L.put(SBN + "oak_c", -30.5, 1289, 0, s=1.2); L.put(SBN + "blossom_b", -37.5, 1310.5, 0, s=1.0); L.put(SBN + "oak_a", -70.8, 1301.4, 0, s=.95) if False else None
    L.strew(BUSH, 46, lambda x, z: 15 < d(x, z) < 57, .8); L.strew(ROCK, 14, lambda x, z: 26 < d(x, z) < 57, .8, s=(.5, .9)); L.strew(["nature/crownlands/flowerbed_a", "nature/crownlands/flowerbed_b"], 16, lambda x, z: 12 < d(x, z) < 34, 1.1, s=(.6, .9))
    return L.done(cell=.25)


def millbrook():
    """Cottages with gardens on their roofs about a well under a blossom tree, and the great windmill on its knoll that is seen from the first hill."""
    T = "town/millbrook/"; L = Lay("millbrook", 80, 900, 100, seed=5, home=(80, 906)); L.paths = True; w = (80, 900, 98); here = lambda x, z: math.hypot(x - 80, z - 900)
    RH, RA, RL, RS = road("hearthglade-millbrook", w), road("millbrook-aurenhal", w), road("millbrook-lanternroot", w), road("stiltmere-millbrook", w)
    for r in (RH, RA, RL, RS): L.way(r, 3.3)
    L.free(80, 900, 7); L.put(T + "well", 80, 900, 25)
    for a in range(20, 380, 60): x, z = polar(80, 900, 2.7, a); L.put(T + "flowerbox", x, z, look(80, 900, x, z)) 
    L.put(SBN + "blossom_c", 70.4, 910.4, 0, s=1.45)
    for a in (200, 270, 340): x, z = polar(70.4, 910.4, 2.6, a); L.put("props/bench_a", x, z, look(70.4, 910.4, x, z))
    # the inn and the houses, each with its garden
    GAPS = [(47.5, 925.6, 2.2), (125.6, 880.8, 1.4), (43, 859.8, 1.8)]      # the straight ways to Florian and to Grandpa Dunn go through two gardens (Ross's first hour, 26)
    def home(m, x, z, yaw, w_, d_, back=6.5, trees=1):
        L.put(T + m, x, z, yaw); f = L.frame(x, z, yaw); W, D = w_ / 2 + 2.6, d_ / 2; pts = [(-W, D - .6), (-W, -D - back), (W, -D - back), (W, D - .6)]; L.run(T + "fence", [f.at(*p) for p in pts], 3, skip=GAPS)
        for k in range(3): f.put(["nature/crownlands/flowerbed_a", "nature/crownlands/flowerbed_b"][k % 2], -W + 1.4 + k * (2 * W - 2.8) / 2, -D - back + 1.4, 0, s=.8)
        if trees: f.put(SBN + ["appletree_a", "appletree_b"][int(x) % 2], W - 2.4, -D - back + 3.2, x * 7)
        f.put("props/barrel_a", -w_ / 2 - .8, -D + 1.2); f.put(["props/woodpile_a", "props/cart_a", "props/beehive_a"][int(z) % 3], -w_ / 2 - 1.0, -D - 1.2, 90)
    home("cottage_a", 43, 916.5, 176, 7, 6); home("cottage_c", 41.5, 879.5, 4, 5.6, 6); home("cottage_b", 60, 884.2, 6, 7.6, 5.6, 5); home("cottage_a", 98, 884.4, -14, 7, 6, 5); home("cottage_b", 124, 889.6, 0, 7.6, 5.6, 6); home("cottage_c", 121, 911.6, 180, 5.6, 6, 5); home("cottage_a", 54, 858, -108, 7, 6, 5) 
    L.put(T + "inn", 58, 916.6, 174); L.spot("inn", 60.8, 910.2, 170); f = L.frame(58, 916.6, 174)
    for x in (-4.4, 4.6): f.put("props/table_a", x, 6.8, 0); f.put("props/stool_a", x - .7, 7.9); f.put("props/stool_a", x + .6, 5.8)
    goods(L, 50.2, 919.5, 6); L.put(T + "arbor", 49.4, 911.8, 174)
    # the smith: a cottage, his fire under a cloth
    L.put(T + "cottage_c", 103.5, 914.2, 180); f = L.frame(97.4, 911.6, 180); f.put("props/forge", 0, -1.6, 0); f.put("props/anvil_a", .2, 1.3, 80); f.put("props/weapon_rack_a", 2.6, -1.4, 0) ; f.put("props/awning", 0, .2, 0, y=3.0, s=1.25, clear=False); f.put("props/barrel_b", -1.9, .8); f.spot("smith", -1.0, 1.7, 0); L.put("town/aurenhal/sign_a", 101.2, 911.0, 180, y=2.6, clear=False)
    # the market by the north road
    L.put(T + "stall_a", 87.8, 890.6, -30); L.put(T + "stall_b", 84.0, 887.4, -45); L.spot("seller", 87.0, 889.2, -30, behind=True); goods(L, 90.6, 888.4, 5); L.put("props/cart_a", 85.4, 881.4, 130)
    L.put("props/quest_board", 74.6, 891.4, 40) if False else L.put("props/quest_board", 88.6, 896.0 - 1.0, -80); L.spot("square", 78.2, 905.4, -8); L.put("props/bunting", 80, 886.6, 0, y=3.4, clear=False) if False else None
    yard(L, 63.4, 872.8, 60, 2).spot("trainer_warrior", 0, 1.4, 20); 
    L.put(T + "arbor", 47.6, 898.0, 90, clear=False) if False else None; L.put("props/wagon", 28, 898.4, 70); L.put("props/orb", 31.6, 899.6); L.put("props/book_stand_a", 32.4, 897.4, 80); L.put("props/rug_a", 30.8, 898.6, 80, clear=False); L.spot("trainer_magician", 33.4, 899.2, 90)
    L.spot("waystone", 88, 909.6, 40); L.free(88, 909.6, 3.6); signpost(L, 74.6, 894.4, ["aurenhal", "lanternroot", "stiltmere", "hearthglade"])
    # the windmill on its knoll, and what it grinds
    mx, mz = 116, 868; my = high(mx, mz); L.put(T + "windmill", mx, mz, -35, s=1.45); f = L.frame(mx, mz, -35); f.put(T + "windmill_sails", 0, 3.9 * 1.45, 0, y=10.2 * 1.45, s=1.45, clear=False, spin=["z", .32]); f.spot("mill", 2.4, 7.4, -20); f.put("props/sack_a", 3.6, 6.4); f.put("props/sack_a", 4.2, 6.9, 40); f.put("props/sack_a", 3.7, 7.3, 80, s=.9); f.put("props/cart_a", -4.6, 7.6, 60); L.way([(84, 896), (98, 893), (108, 884), (112, 876)], 1.6)
    L.run(T + "fence", [polar(mx, mz, 10.5, a) for a in range(-30, 200, 20)] , 3) if False else None
    # fields: wheat of the barn, sunflowers in rows
    L.put(T + "barn", 141, 925, -90); L.spot("field", 131.5, 921, 200); L.put("props/hay_a", 133.4, 929, 0); L.put(T + "haystack", 131, 934, 0); L.put(T + "haystack", 136.6, 936, 40, s=.8); L.put("props/cart_a", 134, 915, 100)
    for i in range(6):
        for j in range(11): L.put(SBN + "sunflower_a", 108.5 + j * 1.7 + .3 * math.sin(i * 3 + j), 922 + i * 2.5 + .3 * math.sin(j * 5 + i), 180 + 30 * math.sin(i + j), s=.9 + .25 * math.sin(i * 2.1 + j * 1.3), clear=False)
    L.put("props/dummy_a", 117, 938.6, 190); L.run(T + "fence", [(105.5, 919.6), (105.5, 937.6), (128.6, 937.6), (128.6, 919.6), (118.5, 919.6)], 3)
    # bees and apples in the south-west
    for k in range(5): L.put("props/beehive_a", 38 + k * 2.5, 936 + .8 * math.sin(k * 2), 175 + k * 6)
    L.spot("bees", 42.5, 932.6, 20)
    for i in range(3):
        for j in range(4): L.put(SBN + ["appletree_a", "appletree_b"][(i + j) % 2], 56 + j * 7, 934 + i * 7 + (j % 2), i * 50 + j * 31, s=1.05)
    L.way([(66, 914), (69, 924), (52, 930), (44, 932)], 1.4)
    # the old man at the water, the watermill
    L.spot("river", 137.2, 859.6, 120); L.put(T + "lamp", 93.4, 904.9, -90 + 0) if False else None
    lamps(L, RH, 17, 4.6, T + "lamp", 6); lamps(L, RL, 17, 4.6, T + "lamp", 12); lamps(L, RS[::-1], 17, 4.6, T + "lamp", 12); lamps(L, RA, 17, 4.6, T + "lamp", 14)
    S = Square(L); S.tell("fruit", 6, -6); S.tell("chess", -7, 4); S.tell("unload", -11, -9); S.tell("crates_cat", 12, 3); S.tell("table", -6, -9); S.tell("tubs", 5, 4); S.tell("tubs", -5, 0); S.beds(T + "lamp", "props/flower_tub_a", 16); S.edges(["nature/sunblossom/daisy_a", "nature/sunblossom/buttercup_a", "nature/sunblossom/clover_a"], 60); S.wide()
    L.strew(OAKS + [SBN + "blossom_a", SBN + "blossom_b"], 26, lambda x, z: 44 < here(x, z) < 92, 4.2, s=(.9, 1.2)); L.strew(BUSH, 60, lambda x, z: 12 < here(x, z) < 80, .9, s=(.7, 1.1)); L.strew(["nature/crownlands/flowerbed_a", "nature/crownlands/flowerbed_b"], 46, lambda x, z: 8 < here(x, z) < 60, 1.0, s=(.6, 1.)); L.strew(ROCK, 12, lambda x, z: 40 < here(x, z) < 90, 1, s=(.6, 1.1))
    # who sees somebody goes straight to him (straight.py; Ross's first hour, 23 and 26): the corners of the fences are open there, for a corner catches and a straight fence lets him slide along; the cart and the hay stand no longer in the way; the garden on the way to Grandpa Dunn has no fence at its back, only its flowers
    L.away("millbrook/fence", (105.85, 878.1, 2.6), (94, 875.2, 2.6), (128.6, 937.6, 2.6), (115.6, 917.4, 3.3), (126.4, 919.6, 2.6), (128.6, 919.6, 2.6), (64.6, 876, 2.6), (118.4, 881.4, 1.6), (122.4, 880.8, 1), (128.8, 880.8, 1), (130.4, 882.2, 1)); L.away("barrel_a", (119.4, 888, 1)); L.away("cart_a", (134, 915, 1)); L.away("hay_a", (133.4, 929, 1))
    L.shift(("stool", "cups", "table_a", "basket"), 73.4, 892.6, 2.6, -12.5, -1.5); L.shift(("crate", "cat_b", "barrel", "basket", "sack"), 92.3, 904, 3.1, 13.5, -9.5)      # the table stood between Hettie and Kester, the crates between Grandpa Dunn and the stone
    f = L.frame(141, 925, -90); f.put(T + "fence", .08, 3.3, 0, sx=1.3); f.put("props/hay_a", -.3, 1.6, 20, solid="no")      # the barn is shut with a hurdle, the hay behind it: open, it caught whoever went to the Humming Meadow
    stalls(L, tailor=(73, 922.6, 165), scribe=(81, 880.6, 345))
    return L.done()


if __name__ == "__main__":
    for f in (hearthglade, millbrook):
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]: f()
