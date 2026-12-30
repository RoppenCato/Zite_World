"""The wild: what stands where the creatures live, and small wonders no quest speaks of. Read lay.py and bits.py first. Owner: Chuck.      python tools/places/wilds_lay.py [sunblossom ...]
One file a zone. Every place where a creature stands (Ross's spots.json: camp, chest, herb, view) and every way stays free; a great piece looks for level free ground near where it is asked for."""
from bits import *
import lay

S = spots(); N = "nature/"; ALL = {}; AT = {}
for s in S.values():
    if s["kind"] == "camp": q = AT.setdefault(s["area"], []); q.append((s["x"], s["z"]))
MID = {k: (sum(p[0] for p in v) / len(v), sum(p[1] for p in v) / len(v)) for k, v in AT.items()}
def n_(zone, *names): return [N + zone + "/" + q for q in names]


class Wild(Lay):
    """A zone's wild. at(area) sets where the next things are asked for, in metres from the area's middle."""
    def __init__(L, id, seed):
        z = next(q for q in lay.json.load(open(os.path.join(GAME, "data", "zones.json"), encoding="utf-8"))["zones"] if q["id"] == id) if 0 else None
        cx, cz = BOX[id]; super().__init__("wild_" + id, cx, cz, 500, seed=seed); L.missed = []
        for s in S.values():
            if s["kind"] in ("camp", "chest", "herb", "view") and abs(s["x"] - cx) < 520 and abs(s["z"] - cz) < 520: L.free(s["x"], s["z"], {"camp": 2.6, "chest": 1.8, "herb": 1.0, "view": 3.0}[s["kind"]])
        for k in NAMES.values(): L.free(k[1], k[2], 70)
        for s in S.values():
            if s["kind"] == "lair": L.free(s["x"], s["z"], s["r"] + 12)
        L.o = (cx, cz)

    def at(L, area, dx=0, dz=0): m = MID.get(area) or area; L.o = (m[0] + dx, m[1] + dz); return L

    def ok(L, m, x, z, yaw, s, off, room=.4, water=False):
        b = LAID.get(m) or KIT[m]["box"]; a = rad(yaw); c, n = math.cos(a), math.sin(a); X = np.linspace(b[0][0] * s, b[1][0] * s, max(2, int((b[1][0] - b[0][0]) * s / 2) + 2)); Z = np.linspace(b[0][2] * s, b[1][2] * s, max(2, int((b[1][2] - b[0][2]) * s / 2) + 2)); H = []
        for p in X:
            for q in Z:
                wx, wz = x + p * c + q * n, z - p * n + q * c
                if (not water and wet(wx, wz)) or L.near(wx, wz, room): return None
                H.append(high(wx, wz))
        return max(H) - min(H) if max(H) - min(H) < off else None

    def set(L, m, dx=0, dz=0, yaw=0, s=1., off=None, reach=26, sink=None, water=False, room=.4, **more):
        """The nearest place to (dx, dz) from the middle where the piece finds level free ground; sunk by most of what the ground is off, so that no corner floats."""
        b = LAID.get(m) or KIT[m]["box"]; off = off or max(.35, .16 * max(b[1][0] - b[0][0], b[1][2] - b[0][2]) * s); best = None
        for r in [0] + list(range(2, max(reach, 90) + 1, 2)):      # past its reach only when nothing nearer will do
            if r > reach and best: break
            for k in range(max(1, int(r * 2))):
                a = k * 2.399; x, z = L.o[0] + dx + r * math.cos(a), L.o[1] + dz + r * math.sin(a); d = L.ok(m, x, z, yaw, s, off, room, water)
                if d is not None and (best is None or d < best[0] - .05): best = (d, x, z)
            if best and best[0] < off * .5: break
        if not best: L.missed.append("%s near %d, %d" % (m, L.o[0] + dx, L.o[1] + dz)); return None
        d, x, z = best; return L.put(m, x, z, yaw, y=-(sink if sink is not None else min(d * .5, .5)) or None, s=s, **more)

    def group(L, ids, n, r=6, dx=0, dz=0, s=(.9, 1.1), face=None, gap=.8, wet_ok=False, **more):
        """n small things within r of the place; face: they look to the middle"""
        x0, z0 = L.o[0] + dx, L.o[1] + dz; k = 0
        for _ in range(n * 30):
            if k >= n: break
            a = L.g.random() * 6.283; q = r * math.sqrt(L.g.random()); x, z = x0 + q * math.cos(a), z0 + q * math.sin(a)
            if L.near(x, z, gap) or (wet(x, z) and not wet_ok): continue
            L.put(ids[k % len(ids)], x, z, look(x, z, x0, z0) if face else L.g.random() * 360, s=s[0] + (s[1] - s[0]) * L.g.random(), **more); k += 1

    def round(L, ids, n, r, dx=0, dz=0, s=1., a0=0., span=360., out=False, **more):
        """A ring; what would stand on a way or a creature is left out"""
        for k in range(n):
            a = rad(a0 + span * k / n); x, z = L.o[0] + dx + r * math.cos(a), L.o[1] + dz + r * math.sin(a)
            if L.near(x, z, .5 * s) or wet(x, z): continue
            L.put(ids[k % len(ids)] if isinstance(ids, (list, tuple)) else ids, x, z, look(x, z, L.o[0] + dx, L.o[1] + dz) + (180 if out else 0), s=s, **more)


BOX = dict(sunblossom=(0, 1080), moonwhisper=(-1000, 970), dragonspine=(-1050, 0), goldsands=(1050, 0), mistveil=(1000, 1000), frostfang=(-1000, -1000), stormcoast=(1020, -1000), evernight=(0, -1050), crownlands=(0, 0))


def zone(seed):
    def deco(fn):
        def go():
            L = Wild(fn.__name__, seed); fn(L); bad = [t for t in L.things if False]; L.done(check=False, picture=False); [print("   no room:", m) for m in L.missed]
        ALL[fn.__name__] = go; return go
    return deco


WAYS = roads()["roads"]


def aside(L, places, what="iceshard", far=8):
    """What stands in the way there goes about `far` metres aside, off the roads and the mobs' places by its own width and more; nothing else is touched (a new throw of the dice would move all of them)."""
    for x, z in places:
        t = min((q for q in L.things if what in q["m"]), key=lambda q: math.hypot(q["x"] - x, q["z"] - z))
        if math.hypot(t["x"] - x, t["z"] - z) > 2: print("   nothing to push aside at", x, z); continue
        b = KIT[t["m"]]["box"]; r = max(b[1][0] - b[0][0], b[1][2] - b[0][2]) / 2 * t.get("s", 1); C = [(abs(high(X, Z) - high(t["x"], t["z"])) + abs(q - far) * .3, X, Z) for q in (far, far + 1.5, far - 1.5, far + 3) for k in range(24) for X, Z in [(t["x"] + q * math.cos(k * .2618), t["z"] + q * math.sin(k * .2618))] if not any(math.hypot(X - c[0], Z - c[2]) < w["wide"] / 2 + r + 4 for w in WAYS for c in w["pts"]) and not L.near(X, Z, r + 1.2) and not wet(X, Z)]
        if not C: L.things.remove(t); print("   no place aside for", t["m"], x, z, ": left out"); continue
        _, X, Z = min(C); print("   aside: %s %.0f, %.0f to %.1f, %.1f" % (t["m"].split("/")[-1], x, z, X, Z)); t["x"], t["z"] = round(X, 2), round(Z, 2)


def fire(L, dx, dz, seats=("props/barrel_b",), n=4, r=2.6, f="props/campfire_a"):
    t = L.set(f, dx, dz, room=1.6)
    if t: o = L.o; L.o = (t["x"], t["z"]); L.round(list(seats), n, r, a0=L.g.random() * 90); L.o = o
    return t


def goblins(L, dx, dz, huts=3):
    """A nest of goblins: huts round a fire, a totem, a fence with holes."""
    f = fire(L, dx, dz, ("props/barrel_b", "props/crate_b", "props/sack_a"), 5)
    if not f: return
    o = L.o; L.o = (f["x"], f["z"])
    for k in range(huts): a = 6.283 * k / huts + L.g.random() * .6; x, z = 8.5 * math.cos(a), 8.5 * math.sin(a); L.set("ruins/sunblossom/goblin_hut", x, z, look(x, z, 0, 0), reach=8, s=.95 + .2 * L.g.random())
    L.set("ruins/sunblossom/goblin_totem", 4.4, -4.4, look(4.4, -4.4, 0, 0), reach=6); L.round("ruins/sunblossom/goblin_fence", 14, 14.5, a0=L.g.random() * 40, span=250); L.group(["props/bone_pile_a", "props/crate_a", "props/sack_a", "props/skull_pike_a"], 7, 11); L.o = o


@zone(11)
def sunblossom(L):
    L.at("goblin_tors"); goblins(L, 0, 0, 4); goblins(L, -42, 26, 2); goblins(L, 40, -28, 2)
    L.at("windmill_fields"); L.set("town/millbrook/windmill", -30, -10, 160) if "town/millbrook/windmill" in KIT else None; L.group(["props/hay_a"], 9, 34); L.set("props/cart_a", 14, 9, 70); L.group(n_("sunblossom", "sunflower_a"), 30, 30, s=(1, 1.3))
    L.at("humming_meadow"); L.group(["props/beehive_a"], 9, 34, s=(.9, 1.3)); L.group(n_("sunblossom", "flowerbush_a", "flowerbush_b", "sunflower_a"), 34, 40)
    L.at("dewdrop_glade"); L.set("ruins/moonwhisper/moon_well", 0, 0, s=.8); L.round(N + "sunblossom/standing_a" if N + "sunblossom/standing_a" in KIT else N + "sunblossom/boulder_a", 9, 11, s=1.1)
    L.at("bramble_run"); L.group(n_("evernight", "thorn_a") + n_("sunblossom", "bush_a"), 12, 34); L.set("props/wagon", 12, -8, 40, sink=.2)
    L.at("bristle_hollow"); L.group(n_("sunblossom", "boulder_a", "rock_b"), 12, 36, s=(1, 1.7)); L.set("ruins/sunblossom/root_arch", 0, 14, 20, s=.7)
    # wonders: a harp the wind plays on a hill, a ring of stones with flowers, a forgotten statue, a picnic, a swing of lanterns at a pond
    L.at((230, 1010)); L.set("props/wonder_harp", 0, 0, 200, s=1.8); L.group(n_("sunblossom", "flowerbush_a", "flowerbush_b"), 9, 6)
    L.at((-330, 960)); L.round("ruins/sunblossom/ram_stone", 8, 9, s=1.0); L.set("props/orb", 0, 0, s=1.6, room=.2); L.group(n_("sunblossom", "flowerbush_a", "sunflower_a"), 12, 7)
    L.at((330, 1290)); L.set("ruins/goldsands/colossus", 0, 0, 220, s=.32, sink=.9); L.group(n_("sunblossom", "flowerbush_b"), 8, 5)
    L.at((160, 1180)); L.set("props/rug_a", 0, 0, 30, room=.2); L.group(["props/basket_a", "props/pot_a", "props/stool_a"], 5, 2.4, gap=.3)
    L.at((-80, 1130)); L.set("props/rowboat", 0, 0, 70, reach=30); L.set("props/fish_rack_a", 5, 3, 20)


@zone(23)
def moonwhisper(L):
    L.at("silkwood"); L.group(["ruins/moonwhisper/web_pillar"], 9, 60, s=(.6, .9), gap=1.8); L.group(["ruins/moonwhisper/eggs"], 9, 55, s=(.7, 1.1), gap=1.4); L.set("ruins/moonwhisper/web_arch", 14, 10, 40, s=.8)
    L.at("fairy_ruins"); L.set("ruins/moonwhisper/moon_well", 0, 0, s=1.2); L.round(n_("mistveil", "ruin_column_a", "ruin_arch_a", "ruin_column_a"), 10, 15, s=1.2); L.round("props/orb", 5, 8, s=1.1, bob=.25); L.group(n_("evernight", "ruin_column_b", "ruin_column_c"), 9, 42, s=(.9, 1.2)); L.group(n_("moonwhisper", "moonflower_a", "glowcap_a"), 26, 34)
    L.at("elder_grove"); L.round(n_("moonwhisper", "glowcap_c"), 9, 13, s=.8); L.set("ruins/moonwhisper/heart_root", 0, 0, 60, s=.8); L.group(n_("moonwhisper", "glowcap_b", "glowcap_a", "root_b"), 24, 44)
    L.at("hunters_rise"); goblins(L, 0, 0, 3); L.group(["props/target_a", "props/fur_rack" if "props/fur_rack" in KIT else "town/emberhall/fur_rack"], 4, 14, gap=1.2); goblins(L, 36, 22, 2)
    L.at("gleamcap_path"); L.group(n_("moonwhisper", "glowcap_c", "glowcap_b"), 14, 46, s=(.9, 1.5)); L.group(["town/lanternroot/mushroom_lamp_c"], 6, 40)
    L.at("moonpool"); L.set("props/wonder_harp", 0, 46, 180, s=1.5); L.set("props/rowboat", -8, 40, 30)
    # wonders: a stair that leads nowhere, a circle of small lights round a sleeping stone, a lantern tree
    L.at((-1330, 1130)); L.set("town/lanternroot/spiral_stair", 0, 0, 0, off=1.2); L.set("props/orb", 3.8, 1, bob=.4, s=1.4)
    L.at((-700, 760)); L.round("town/lanternroot/mushroom_lamp_c", 8, 6); L.set(N + "sunblossom/boulder_a", 0, 0, 0, s=2.0)
    L.at((-1200, 1050)); L.round(n_("moonwhisper", "glowcap_a", "glowcap_b"), 16, 7.5, s=.8); L.set("props/shrine", 0, 0, 90)
    L.at((-640, 1120)); L.set("props/bookshelf_a", 0, 0, 40); L.set("props/stool_a", 1.4, 1, 0, room=.1); L.set("town/lanternroot/mushroom_lamp_b", -1.8, .6, 0, room=.1)


@zone(37)
def dragonspine(L):
    L.at("copperdig"); L.set("town/copperdig/mine_entrance", -8, -22, 10, off=4.0, sink=.3, reach=40); L.set("town/copperdig/crane", 12, -8, 200); [L.set("town/copperdig/hut", x, z, y) for x, z, y in ((22, 14, 230), (-24, 10, 120), (6, 26, 180))]; [L.set("town/copperdig/scaffold_" + "ab"[k % 2], x, z, k * 50) for k, (x, z) in enumerate(((-16, -10), (28, -14), (-34, -8)))]
    L.group(["town/copperdig/minecart", "town/copperdig/ore_pile_a", "town/copperdig/ore_pile_b", "town/copperdig/candles_a", "props/crate_b"], 18, 34); L.group(["town/copperdig/lamp"], 7, 34)
    L.at("feather_crags"); L.group(["ruins/dragonspine/storm_spike"], 4, 44, s=(.5, .8), gap=2.4); L.group(["props/bone_pile_a", N + "dragonspine/bones_a", N + "stormcoast/driftwood_a"], 12, 44)
    L.at("trollbridge"); L.group(["props/skull_pike_a"], 9, 50); L.group(["props/bone_pile_a", N + "dragonspine/bones_a", "props/barrel_b", "props/cart_a"], 12, 46); L.set("ruins/mistveil/troll_mound", 28, -28, 200); L.set("ruins/mistveil/troll_mound", -30, 40, 40); fire(L, 16, 34, ("props/bone_pile_a",), 3); fire(L, 22, -40, ("props/bone_pile_a",), 3)
    L.at("crystal_hollow"); [L.set(N + "dragonspine/crystal_giant_" + "ab"[k % 2], x, z, k * 77, s=q, off=3) for k, (x, z, q) in enumerate(((-24, -12, 1.6), (30, 18, 1.3), (6, -40, 1.9), (-40, 30, 1.2), (44, -26, 1.4)))]; L.group(n_("dragonspine", "crystal_a", "crystal_b", "crystal_c", "crystal_d"), 26, 60, s=(1, 1.8)); L.group(["ruins/dragonspine/vault_pillar"], 4, 40, s=(.8, 1), gap=2.2)
    L.at("wyvern_roost"); L.set("ruins/dragonspine/storm_nest", 10, 10, 40, s=.6, off=2.2, reach=40); L.set("ruins/dragonspine/storm_nest", -40, -24, 10, s=.5, off=2, reach=30); L.group(["props/bone_pile_a", N + "dragonspine/bones_a"], 14, 50)
    # wonders: a dwarf's seat over the view, a frozen bell, a shield wall of the old war
    L.at((-700, -130)); L.set("town/anvilrest/hearth", 0, 0, 90) if "town/anvilrest/hearth" in KIT else L.set("props/forge", 0, 0, 90); L.group(["props/anvil_a", "props/armour_stand_a", "props/weapon_rack_a"], 5, 5)
    L.at((-1330, 260)); L.set("props/wonder_harp", 0, 0, 120, s=2.2); L.at((-1180, -60)); L.round("ruins/dragonspine/vault_pillar", 6, 9, s=.7); L.set("props/orb", 0, 0, bob=.5, s=2.0)
    L.at((-930, 300)); L.set("ruins/evernight/great_sword", 0, 0, 30, s=.6, off=1.4); L.group(n_("dragonspine", "crystal_b", "rock_a"), 8, 6)


@zone(41)
def goldsands(L):
    L.at("caravan_wreck"); [L.set("ruins/goldsands/wagon_wreck", x, z, y) for x, z, y in ((0, 0, 30), (12, -7, 100), (-13, 6, 210), (4, 14, 290))]; L.group(["props/crate_a", "props/crate_b", "props/barrel_a", "town/tombs/jar_a", "props/sack_a", "props/rug_a"], 24, 20); L.group([N + "goldsands/ribs_a", "props/bone_pile_a"], 5, 30); [L.set("town/saffra/tent_a", x, z, y) for x, z, y in ((30, 22, 220), (-34, -16, 60)) if "town/saffra/tent_a" in KIT]; fire(L, 24, 14, ("props/crate_b", "props/barrel_b"), 4)
    L.at("scarab_dunes"); L.group(n_("goldsands", "ribs_a", "skull_a", "ruin_column_c"), 11, 56, s=(.8, 1.3), gap=1.6); L.set("ruins/goldsands/colossus", 26, -18, 200, s=.7, sink=5.5, off=3)
    L.at("whispering_waste"); [L.set("town/tombs/obelisk", x, z, y, s=q) for x, z, y, q in ((0, 0, 20, 1.3), (30, -26, 70, 1.0), (-36, 20, 0, .9))]; L.group(n_("goldsands", "ruin_wall_a", "ruin_column_a", "ruin_column_b", "ruin_wall_b"), 14, 52, s=(.9, 1.3), gap=1.4)
    L.at("stinger_canyon"); L.set("ruins/goldsands/rock_gate", 0, 0, 90, s=.8, off=3.5, reach=50); L.group(n_("goldsands", "ribs_a", "boulder_a", "skull_a"), 14, 52, s=(1, 1.7), gap=1.4)
    # the city of the dead: three pyramids in a row along the way, a sphinx before the largest, guards on both sides of the way
    L.at((1180, -210)); [L.set("town/tombs/pyramid", x, z, y, s=q, off=4.5, reach=34, sink=.6) for x, z, y, q in ((-46, -52, 0, 1.25), (52, -44, 0, 1.0), (-58, 44, 0, .8), (30, 62, 45, .7))]; L.set("town/tombs/sphinx", -14, -30, 20, s=1.3, reach=30); L.set("town/tombs/sphinx", 40, 14, 250, s=1.1, reach=30); L.group(["town/tombs/obelisk"], 7, 66, s=(.8, 1.2), gap=1.8); L.group(["town/tombs/guard_statue"], 8, 56, s=(1, 1.3), gap=1.4); L.group(["town/tombs/hall_column", N + "goldsands/ruin_column_b"], 16, 74, s=(.8, 1.1), gap=1.3); L.group(["town/tombs/jar_a", "town/tombs/jar_b", "town/tombs/brazier"], 18, 50); L.set("town/tombs/temple_gate", 4, 34, 200, reach=36)
    # wonders: a boat in the desert, a ring of jars that hum, a mirror of water with one palm
    L.at((760, 260)); L.set("town/blackwake/ship", 0, 0, 40, s=.8, sink=2.2, off=5, reach=40); L.group(["props/barrel_b", "props/crate_a", "town/tombs/jar_b"], 6, 12)
    L.at((1280, 260)); L.round(["town/tombs/jar_a", "town/tombs/jar_b"], 12, 5, s=1.3); L.set("props/orb", 0, 0, bob=.4, s=1.8); L.at((1060, 330)); L.set("props/wonder_harp", 0, 0, 300, s=2); L.at((700, -90)); L.set("ruins/goldsands/colossus", 0, 0, 140, s=.8, sink=9, off=3, reach=30)


@zone(53)
def mistveil(L):
    L.at("scaleback_huts"); [L.set("town/stiltmere/lizard_hut_" + "ab"[k % 2], x, z, look(x, z, 0, 0), reach=16) for k, (x, z) in enumerate(((14, 6), (-14, 10), (4, -18), (-20, -14), (26, -12), (-6, 28)))]; L.set("town/stiltmere/lizard_totem", 0, 0, 20, s=1.6); L.group(["town/stiltmere/lizard_totem"], 5, 40, s=(.9, 1.2)); L.group(["town/stiltmere/net_rack", "props/fish_rack_a", "props/skull_pike_a", "props/pot_b", "props/basket_a"], 18, 34); fire(L, 6, 6, ("props/pot_b", "props/stool_a"), 5)
    L.at("leech_shallows"); L.group(["town/stiltmere/boat", "props/rowboat"], 4, 50, gap=1.4, wet_ok=True); L.group(n_("mistveil", "deadtree_a", "cattail_a", "reeds_a"), 26, 55, wet_ok=True)
    L.at("sunken_graves"); L.group(n_("mistveil", "grave_a", "grave_b"), 46, 60, s=(.9, 1.3)); L.set("ruins/mistveil/bell_tower", 8, -6, 30, reach=40); L.group(n_("mistveil", "ruin_arch_a", "ruin_column_a"), 9, 46, s=(1, 1.4), gap=1.5); L.group(["town/evernight/fence"], 12, 48, gap=1.4); L.group(["town/lastlight/lamp" if "town/lastlight/lamp" in KIT else "town/stiltmere/lamp"], 5, 44)
    L.at("bogtroll_mounds"); [L.set("ruins/mistveil/troll_mound", x, z, look(x, z, 0, 0) + 20, s=q, reach=18, off=1.6) for x, z, q in ((18, 10, 1.2), (-20, 14, 1.0), (6, -26, 1.3), (-34, -18, .9), (42, -18, 1.0))]; L.group(["props/bone_pile_a", "props/skull_pike_a", N + "dragonspine/bones_a"], 16, 44)
    L.at("witchlight_fen"); [L.set("ruins/mistveil/witch_hat_hut", x, z, y, reach=30) for x, z, y in ((16, -12, 220), (-28, 20, 100), (36, 30, 250))]; L.group(["props/cauldron_a"], 4, 34, s=(1, 1.4)); L.group(["props/torch_a", "town/stiltmere/lamp", "props/skull_pike_a"], 14, 46); L.group(n_("moonwhisper", "glowcap_b", "glowcap_a"), 18, 50)
    # wonders: a table laid for tea in the bog, a boat full of flowers, a door without a house
    L.at((960, 780)); L.set("props/table_a", 0, 0, 20); L.round("props/stool_a", 4, 1.5); L.set("props/lamp_a", 2.6, 1.8, 0, room=.1); L.at((1000, 1180)); L.set("props/rowboat", 0, 0, 60, reach=30, water=True); L.group(n_("sunblossom", "flowerbush_a", "flowerbush_b"), 7, 4, wet_ok=True)
    L.at((1240, 1180)); L.set("town/evernight/arch", 0, 0, 40, s=.55); L.group(["props/orb"], 3, 5, bob=.3); L.at((760, 1010)); L.set("props/shrine", 0, 0, 200, reach=30); L.group(n_("mistveil", "cattail_a"), 8, 5)


@zone(61)
def frostfang(L):
    L.at("howling_firs"); L.group(["town/emberhall/totem"], 4, 46, s=(.8, 1)); L.set("town/emberhall/watchtower", 20, 10, 200, reach=40); L.group(["props/bone_pile_a", "town/emberhall/sled", "props/woodpile_a"], 9, 44)
    L.at("yeti_terraces"); L.group(n_("frostfang", "iceshard_d", "iceshard_c", "iceshard_b"), 24, 60, s=(1.1, 2)); L.set("ruins/frostfang/ice_arch", 0, 8, 30, s=.9, off=3, reach=40); L.group(["props/bone_pile_a", N + "frostfang/bones_a"], 14, 46)
    L.at("mirror_lake"); L.group(n_("frostfang", "iceshard_a", "iceshard_d", "iceshard_b"), 22, 66, s=(1, 2.2), wet_ok=True); L.set("props/fish_rack_a", 30, 30, 30, reach=40); L.set("town/emberhall/giant_tent", 40, 24, 230, s=.6, reach=40)
    # giants: all of it three times a man's size
    L.at((-1270, -790)); [L.set("town/emberhall/giant_tent", x, z, look(x, z, 0, 0), s=q, reach=20, off=2) for x, z, q in ((18, 14, 1.2), (-20, 16, 1.3), (-4, -26, 1.1), (30, -14, 1.0))]; L.set("town/emberhall/giant_table", 0, 6, 40, s=1.2); L.group(["town/emberhall/brazier"], 5, 26, s=(1.4, 1.8), gap=1.4); L.group(["town/emberhall/totem"], 6, 36, s=(1.3, 1.7), gap=1.4); L.group(["town/emberhall/fur_rack"], 4, 28, s=(1.8, 2.2), gap=1.2); L.set("ruins/dragonspine/skull_gate", 0, 44, 180, s=.9, off=2.5, reach=26)
    castle_rime(L)
    L.at((-700, -1180)); L.set("town/rime/statue", 0, 0, 40, s=1.4); L.round(n_("frostfang", "iceshard_b", "iceshard_c"), 9, 7, s=1.2); L.at((-960, -620)); L.set("props/wonder_harp", 0, 0, 200, s=2); L.at((-1180, -1080)); L.set("town/blackwake/ship", 0, 0, 70, s=.9, sink=1.4, off=4.5, reach=60); L.at((-620, -700)); L.set("ruins/evernight/great_sword", 0, 0, 0, s=.6, off=1.5); L.group(n_("frostfang", "iceshard_a"), 7, 5)
    aside(L, ((-888, -1109), (-898, -1114), (-1134, -1190), (-869, -1083), (-1085, -880), (-834, -1110)))      # on the road, or where mobs live (Roland, GD)


def walls(L, cx, cz, r, step, wall, tower, gates, gate, Y=None, n=8, s=1., ts=1.):
    """A castle's ring of n sides: a tower at each corner, wall between, a gate where a way goes through: gates = angles."""
    f = lambda k: polar(cx, cz, r, k * 360 / n + 180 / n); long = (KIT[wall]["box"][1][0] - KIT[wall]["box"][0][0]) * s * .98
    for k in range(n):
        a, b = f(k), f(k + 1); L.put(tower, a[0], a[1], look(a[0], a[1], cx, cz) + 180, y=-.6, s=ts); side = (k + 1) * 360 / n; g = [q for q in gates if abs((q - side + 180) % 360 - 180) < 180 / n]; d = math.hypot(b[0] - a[0], b[1] - a[1]); u = ((b[0] - a[0]) / d, (b[1] - a[1]) / d); face = look((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, cx, cz) + 180; t0 = (KIT[tower]["box"][1][0]) * ts * .7; spans = [(t0, d - t0)]
        if g:
            w = (KIT[gate]["box"][1][0] - KIT[gate]["box"][0][0]) * s / 2; q = rad(g[0]); q0 = rad(side); m = d / 2 + math.tan(q - q0) * math.cos(rad(180 / n)) * r; m = min(max(m, t0 + w), d - t0 - w); L.put(gate, a[0] + u[0] * m, a[1] + u[1] * m, face, s=s); spans = [(t0, m - w), (m + w, d - t0)]
        for p, q in spans:
            if q - p < 1.5: continue
            c = max(1, round((q - p) / long)); sx = (q - p) / c / ((KIT[wall]["box"][1][0] - KIT[wall]["box"][0][0]))
            for i in range(c): t = p + (q - p) * (i + .5) / c; L.put(wall, a[0] + u[0] * t, a[1] + u[1] * t, face, sx=sx * 1.004, y=-.5)


def castle_rime(L):
    """A castle of ice, its keep like a tooth; gates where the ways come in."""
    c = (-1170, -1190); g = [ang(c, p) for p in cross("castle_rime", c, 50)]; walls(L, *c, 50, 0, "town/rime/wall", "town/rime/tower", g, "town/rime/gate"); L.at(c); far = max(range(0, 360, 10), key=lambda a: min([abs((a - q + 180) % 360 - 180) for q in g] or [180])); k = polar(0, 0, 25, far); L.set("town/rime/keep", k[0], k[1], look(k[0], k[1], 0, 0), s=1.1, reach=16, off=4, room=0)
    L.round("town/rime/column", 10, 33, s=1.1); L.round("town/rime/statue", 7, 16, s=1.3); L.group(["town/rime/lamp"], 10, 40); L.group(n_("frostfang", "iceshard_b", "iceshard_c", "snowdrift_a"), 18, 44)


def ang(c, p): return deg(math.atan2(p[1] - c[1], p[0] - c[0])) % 360
def cross(what, c, r):
    """Where Ross's ways cross a round"""
    out = []
    for w in roads()["roads"]:
        P = [(p[0], p[2]) for p in w["pts"]]
        for a, b in zip(P, P[1:]):
            da, db = math.hypot(a[0] - c[0], a[1] - c[1]) - r, math.hypot(b[0] - c[0], b[1] - c[1]) - r
            if da * db < 0: t = da / (da - db); q = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); out += [q] if all(math.hypot(q[0] - e[0], q[1] - e[1]) > 12 for e in out) else []
    return out


@zone(71)
def stormcoast(L):
    L.at("wreckers_beach"); L.set("ruins/stormcoast/wreck_ribs", 0, -30, 30, s=1.3, reach=50); L.set("ruins/stormcoast/wreck_ribs", 40, -50, 80, reach=50); L.set("ruins/stormcoast/pirate_tower", -20, 8, 60, reach=40); L.group(["props/crate_a", "props/crate_b", "props/barrel_b", N + "stormcoast/driftwood_a", "town/blackwake/keg"], 24, 46); [L.set("town/blackwake/tent", x, z, y) for x, z, y in ((14, 14, 200), (-6, 24, 140), (24, -6, 260))]; fire(L, 8, 10, ("props/barrel_b", "props/crate_b"), 5)
    L.at("screaming_cliffs"); L.group(["ruins/dragonspine/storm_spike"], 5, 44, s=(.5, .9), gap=2); L.set("ruins/dragonspine/storm_nest", 0, 0, 30, s=.5, off=2.4, reach=40); L.group(["props/bone_pile_a"], 8, 40)
    L.at("tidepools"); L.group(n_("stormcoast", "coral_a", "coral_b", "coral_c", "shell_a", "shell_b"), 40, 60, s=(1, 2)); L.set("ruins/stormcoast/siren_shell", 0, 0, 90, s=1.2); L.set("ruins/stormcoast/sea_arch", 30, 40, 50, s=.8, off=4, reach=50)
    L.at("siren_skerries"); [L.set("ruins/stormcoast/siren_shell", x, z, look(x, z, 0, 0), s=q) for x, z, q in ((0, 14, 1.6), (34, -20, 1.0), (-30, -24, 1.1))]; L.set("ruins/stormcoast/sea_arch", -10, -40, 20, s=.9, off=4, reach=40); L.group(n_("stormcoast", "coral_a", "coral_c", "shell_b"), 30, 60, s=(1, 1.9)); L.set("ruins/stormcoast/wreck_ribs", 40, 26, 130, reach=40)
    # the pirates' cove: a ship at anchor, houses of her older sisters, guns to the sea
    c = (1080, -1190); L.at(c); [L.set("town/blackwake/shack_" + "ab"[k % 2], x, z, look(x, z, 0, 0), reach=18, off=1.4) for k, (x, z) in enumerate(((-24, 6), (22, 18), (-10, 26), (4, 34)))]; [L.set("town/blackwake/tent", x, z, look(x, z, 0, 0), reach=16) for x, z in ((-30, -10), (12, 10), (30, 30))]; L.set("ruins/stormcoast/pirate_tower", 34, 6, 250, reach=34); fire(L, -4, 6, ("props/barrel_b", "props/crate_b", "town/blackwake/keg"), 6); L.group(["town/blackwake/cannon"], 6, 34, gap=1.2); L.group(["town/blackwake/flag"], 5, 40, gap=1); L.group(["town/blackwake/keg", "props/barrel_b", "props/crate_a", "props/crate_b", "props/sack_a"], 26, 36); L.set("town/blackwake/treasure", -16, -8, 20)
    sea = max(((x, z) for x in range(1030, 1130, 5) for z in range(-1290, -1200, 5) if wet(x, z)), key=lambda p: min(math.hypot(p[0] - a, p[1] - b) for a in range(1000, 1161, 10) for b in range(-1310, -1150, 10) if not wet(a, b))); L.put("town/blackwake/ship", sea[0], sea[1], 70, Y=0.)
    L.at("serpent_sound"); L.group(n_("stormcoast", "coral_a", "rock_b", "shell_a"), 22, 60, s=(1, 1.8)); L.group([N + "goldsands/ribs_a"], 4, 50, s=(1.2, 1.8), gap=2)
    L.at((760, -980)); L.set("props/wonder_harp", 0, 0, 90, s=2.2, reach=40); L.at((980, -640)); L.round(N + "mistveil/ruin_column_a", 7, 8, s=1.2); L.set("props/orb", 0, 0, bob=.4, s=1.8); L.at((1000, -1060)); L.set("props/shrine", 0, 0, 200, reach=30); L.at((1200, -760)); L.set("town/blackwake/mast", 0, 0, 40, reach=30); L.set("props/chest_a", 3, 2, 200) if 0 else None


@zone(83)
def evernight(L):
    c = (0, -1262); g = [ang(c, p) for p in cross("castle", c, 54)]; walls(L, *c, 54, 0, "town/evernight/castle_wall", "town/evernight/castle_tower", g, "town/evernight/castle_gate", n=8); L.at(c); far = max(range(0, 360, 10), key=lambda a: min([abs((a - q + 180) % 360 - 180) for q in g] or [180])); k = polar(0, 0, 24, far); L.set("town/evernight/castle_keep", k[0], k[1], look(k[0], k[1], 0, 0), reach=16, off=4, room=0)
    L.round("town/evernight/lamp", 10, 34); L.round("town/evernight/banner", 8, 20, s=1.2); L.group(["ruins/evernight/great_sword"], 3, 36, s=(.6, .8), gap=1.6); L.group(["town/evernight/brazier"], 6, 32, gap=1); L.group(n_("evernight", "nightrose_a", "glowbush_a"), 20, 44)
    for k in range(6): a = k * 60 + 30; L.put("town/evernight/floating_ruin_" + "abc"[k % 3], c[0] + 76 * math.cos(rad(a)), c[1] + 76 * math.sin(rad(a)), a, y=26 + 9 * (k % 3), clear=False, solid="no", bob=1.0, s=1.1)
    L.at((200, -820)); L.set("town/evernight/abbey", 8, 0, 270, reach=26, off=3, room=.2); L.group(n_("evernight", "ruin_column_a", "ruin_column_b", "ruin_column_c"), 12, 34, s=(1, 1.4), gap=1.4); L.group(n_("mistveil", "grave_a", "grave_b"), 26, 40, s=(1, 1.3)); L.group(["town/evernight/lamp"], 6, 36); L.group(["town/evernight/fence"], 10, 38, gap=1.4)
    L.at("ashen_march"); L.group(["ruins/evernight/great_sword"], 5, 56, s=(.5, .9), gap=2); L.group(["props/bone_pile_a", "props/banner_a", "props/weapon_rack_a", "props/skull_pike_a"], 20, 56); L.group(n_("evernight", "deadtree_a", "thorn_a", "shard_a"), 22, 60)
    L.at("knights_field"); L.group(["ruins/evernight/great_sword"], 6, 60, s=(.6, 1.1), gap=2); L.group(["town/evernight/banner"], 8, 56, gap=1.2); L.group(["props/armour_stand_a", "props/bone_pile_a", "props/weapon_rack_a"], 20, 56); L.set("town/evernight/arch", 0, 0, 40, reach=40)
    L.at("shattered_gardens"); L.group(["town/evernight/arch"], 3, 44, s=(.8, 1), gap=2.6); L.group(n_("evernight", "ruin_column_a", "ruin_column_c"), 14, 52, s=(1.1, 1.4), gap=1.4); L.group(n_("evernight", "nightrose_a", "glowbush_a"), 40, 54); L.group(["props/orb"], 6, 44, s=(1.2, 1.6), bob=.35); L.set("ruins/moonwhisper/moon_well", 0, 8, s=1.5, reach=30)
    for k in range(9): m = MID["shattered_gardens"]; L.put("town/evernight/floating_ruin_" + "abc"[k % 3], m[0] + (28 + 9 * (k % 4)) * math.cos(k * 2.4), m[1] + (28 + 9 * (k % 4)) * math.sin(k * 2.4), k * 50, y=11 + 6 * (k % 4), clear=False, solid="no", bob=.8, s=.7 + .2 * (k % 3))
    L.at("dragon_graves"); [L.set("ruins/evernight/dragon_skull", x, z, y, s=q, off=2.5) for x, z, y, q in ((0, 0, 30, 1.7), (34, 24, 200, 1.1), (-36, 18, 100, 1.2), (14, -36, 300, 1.0))]; L.group([N + "goldsands/ribs_a"], 9, 60, s=(1.6, 2.8), gap=2.2, tint="") if 0 else L.group([N + "goldsands/ribs_a"], 9, 60, s=(1.6, 2.8), gap=2.2); L.group(["props/bone_pile_a", N + "evernight/shard_b"], 18, 60)
    L.at((-300, -900)); L.set("props/wonder_harp", 0, 0, 160, s=2.2, reach=30); L.at((330, -960)); L.round("props/orb", 7, 6, bob=.4, s=1.3); L.set("props/bookshelf_a", 0, 0, 30, s=1.6); L.at((120, -1000)); L.set("town/evernight/window_wall", 0, 0, 60, reach=30); L.at((-60, -900)); L.set("props/table_a", 0, 0, 20); L.set("town/evernight/lamp", 2.4, 1, 0, room=.1)


@zone(97)
def crownlands(L):
    """The green round the lake: from here he sees the city whole for the first time."""
    for a, m in ((20, "shrine"), (64, "bench"), (112, "bench"), (160, "harp"), (200, "bench"), (247, "statue"), (292, "bench"), (338, "tent")):
        x, z = polar(0, 0, 345, a); L.at((x, z)); y = look(x, z, 0, 0)
        if m == "bench": L.set("props/bench_a", 0, 0, y); L.set("props/lamp_a", 2.4, 0, y, room=.1); L.group(n_("crownlands", "flowerbed_a", "flowerbed_b"), 7, 5)
        elif m == "harp": L.set("props/wonder_harp", 0, 0, y, s=2.4); L.round(N + "crownlands/flowerbed_a", 12, 6)
        elif m == "statue": L.set("town/aurenhal/statue_a" if "town/aurenhal/statue_a" in KIT else "props/shrine", 0, 0, y, s=1.4); L.round(N + "crownlands/flowerbed_b", 10, 5)
        elif m == "shrine": L.set("props/shrine", 0, 0, y, s=1.4); L.round(N + "crownlands/flowerbed_a", 8, 4)
        else: L.set("props/wagon", 0, 0, y + 70); fire(L, 5, 3, ("props/stool_a", "props/crate_a"), 4); L.group(["props/crate_a", "props/barrel_a", "props/sack_a"], 6, 5)


if __name__ == "__main__":
    for k, go in ALL.items():
        if len(sys.argv) < 2 or k in sys.argv[1:]: go()
