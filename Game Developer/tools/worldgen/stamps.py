"""Which models the painted maps are drawn with, for game/tests/stamps.gd to photograph. Owner: Ross.
python tools/worldgen/stamps.py          writes out/stamps/list.json; then the command that stands in game/tests/stamps.gd (it needs the graphics card, half a minute); then maps.py"""
import glob, json, math, os
import numpy as np
from nz import HALF, N, STEP
from plan import HUBS, LAND, ZONES
import roofs

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "stamps"); PL = roofs.PL
TREES = dict(sunblossom="oak_a oak_b oak_c birch_a birch_b blossom_a blossom_b blossom_c poplar_a poplar_b appletree_a appletree_b standing_stone_a standing_stone_b standing_stone_c",
             moonwhisper="moontree_a moontree_b moontree_c elder_a elder_b elder_c twisted_a twisted_b glowcap_a glowcap_b glowcap_c crystal_a crystal_b", dragonspine="pine_a pine_b pine_c dwarfpine_a snowpine_a snowpine_b crystal_a crystal_b crystal_c crystal_d crystal_giant_a crystal_giant_b spire_a spire_b",
             crownlands="blossom_a blossom_b blossom_c cypress_a cypress_b plane_a plane_b", goldsands="palm_a palm_b palm_c acacia_a acacia_b cactus_a cactus_b cactus_c cactus_d mesa_a mesa_b rockarch_a ruin_column_a ruin_statue_a obelisk_a ribs_a",
             mistveil="willow_a willow_b willow_c mangrove_a mangrove_b deadtree_a deadtree_b deadtree_c cattail_a reeds_a lily_a lily_b", frostfang="fir_a fir_b fir_c deadfir_a icetree_a icetree_b icespire_a icespire_b iceshard_a iceshard_b iceshard_c iceshard_d",
             stormcoast="windpine_a windpine_b windpine_c seastack_a seastack_b seastack_c whalebone_a", evernight="moonwood_a moonwood_b moonwood_c deadtree_a deadtree_b floating_rock_a floating_rock_b floating_rock_c shard_a shard_b shard_c ruin_arch_a dragonbone_a")
CITY_PITCH, CITY_LOW = 52, 41.0
TURNS = 4                 # so many sides of each tree
YAWS = 24                 # a house is photographed as it stands, to the nearest of so many turns
# what stands together and is one sign: name -> the file, the middle, how far, what not
GROUPS = dict(evernight_castle=("wild_evernight", 0, -1262, 95, "floating"), castle_rime=("wild_frostfang", -1170, -1188, 80, "blackwake"), necropolis=("wild_goldsands", 1172, -240, 105, "props"), abbey=("wild_evernight", 210, -822, 42, "props"),
              giants=("wild_frostfang", -1268, -770, 48, "props"), pirates=("wild_stormcoast", 1092, -1206, 40, "nature"), lighthouse=("gullsrest", 888, -788, 6, "props"), wreck=("wild_stormcoast", 676, -872, 30, "nature"))
ALONE = {"windmill": [dict(m="town/millbrook/windmill"), dict(m="town/millbrook/windmill_sails", y=0)], "galleon": [dict(m="town/blackwake/galleon", yaw=1.2)], "ship": [dict(m="town/blackwake/ship", yaw=1.3)], "boat": [dict(m="town/gullsrest/ship", yaw=1.2)],
         "keep": [dict(m="town/evernight/castle_keep")], "pyramid": [dict(m="town/tombs/pyramid", yaw=.5)], "hollow_tree": [dict(m="ruins/moonwhisper/hollow_tree")], "storm_nest": [dict(m="ruins/dragonspine/storm_nest")], "sea_arch": [dict(m="ruins/stormcoast/sea_arch", yaw=.3)],
         "bridge_stone": [dict(m="props/bridge_stone")], "bridge_side": [dict(m="props/bridge_stone", yaw=math.pi / 2)], "palace": [dict(m="town/saffra/palace")], "hall": [dict(m="town/emberhall/great_hall", yaw=.3)], "roothouse": [dict(m="town/lanternroot/roothouse_b", yaw=.3)],
         "stilt": [dict(m="town/stiltmere/stilt_house_a", yaw=.4)], "hold": [dict(m="town/anvilrest/hold_gate", yaw=.2)], "tent": [dict(m="town/lastlight/command_tent", yaw=.3)], "treehouse": [dict(m="town/hearthglade/treehouse_a", yaw=.3)], "cottage": [dict(m="town/millbrook/cottage_b", yaw=.4)],
         "crown_hall": [dict(m="town/aurenhal/crown_hall")], "anchor": [dict(m="town/aurenhal/zite_anchor")]}


def layout(f): return json.load(open(os.path.join(PL, f + ".json"), encoding="utf-8"))
def turn(y): return round((y % (2 * math.pi)) / (2 * math.pi) * YAWS) % YAWS
def key(t): return "%s@%d" % (t["m"], turn(t.get("yaw", 0)))


def built(t, kit):
    """Is it one of the things of a town that a map shows?"""
    b = kit.get(t["m"], {}).get("box")
    if not b or not t["m"].startswith("town/") or "sails" in t["m"]: return False
    n = t["m"].split("/")[-1]; s = t.get("s", 1); w = max(b[1][0] - b[0][0], b[1][2] - b[0][2]) * s; h = b[1][1] * s
    return h > 2.2 and w > 2.2 and not any(q in n for q in ("wall", "stairs", "stair", "terrace", "bridge", "banner", "walk", "deck", "palisade", "plaza", "arch", "fence", "hedge", "column", "lamp", "statue", "rail", "foot"))


def main():
    k = layout("kit"); kit = k.get("kit", k); L = []; seen = set()
    for z in ZONES:
        for n in TREES[z].split():
            m = "nature/%s/%s" % (z, n)
            for i in range(TURNS): L.append({"key": "%s@%d" % (m, i), "pitch": 30, "things": [{"m": m, "yaw": i * 2 * math.pi / TURNS + .35}]})
    for h in HUBS:
        for t in layout(h)["things"]:
            if built(t, kit) and key(t) not in seen:
                seen.add(key(t)); q = [{"m": t["m"], "yaw": turn(t.get("yaw", 0)) * 2 * math.pi / YAWS}]
                if t["m"].endswith("/windmill"): q = mill(q[0]["yaw"])
                L.append({"key": key(t), "pitch": 38, "things": q})
    for n, (f, x, z, r, no) in GROUPS.items():
        q = [t for t in layout(f)["things"] if math.hypot(t["x"] - x, t["z"] - z) < r and no not in t["m"] and not t["m"].startswith("props/") and "sails" not in t["m"]]; low = min(float(t.get("Y", t.get("y", 0))) for t in q)
        L.append({"key": "group/" + n, "pitch": 32, "things": [dict(m=t["m"], x=t["x"] - x, z=t["z"] - z, y=(t["Y"] - low if "Y" in t else t.get("y", 0)), yaw=t.get("yaw", 0), s=t.get("s", 1), sx=t.get("sx", 1)) for t in q]})
    c = city(); L += [c, {k: v for k, v in dict(c, key="group/aurenhal_things").items() if k != "ground"}]
    for n, q in ALONE.items(): L.append({"key": "one/" + n, "pitch": 26, "things": mill(.5) if n == "windmill" else q})
    os.makedirs(OUT, exist_ok=True); json.dump(L, open(os.path.join(OUT, "list.json"), "w")); print(len(L), "to photograph; groups of", [len(q["things"]) for q in L if q["key"].startswith("group")])


def city():
    """Aurenhal whole, with its ground, from above: maps.py draws it out again so that its plan lies true."""
    h = np.fromfile(os.path.join(LAND, "height.bin"), "<f4").reshape(N, N); y = lambda x, z: float(h[int(round((z + HALF) / STEP)), int(round((x + HALF) / STEP))]); no = ("props/", "nature/", "bunting", "banner", "lamp", "rug", "flowerbox", "crate", "barrel", "bench")
    T = [t for t in layout("aurenhal")["things"] if not any(q in t["m"] for q in no) or any(q in t["m"] for q in ("blossom_", "cypress_", "plane_"))]
    return {"key": "group/aurenhal", "pitch": CITY_PITCH, "px": 3000, "ground": 214, "low": CITY_LOW, "things": [dict(m=t["m"], x=t["x"], z=t["z"], y=(t["Y"] if "Y" in t else y(t["x"], t["z"]) + t.get("y", 0)) - CITY_LOW, yaw=t.get("yaw", 0), s=t.get("s", 1), sx=t.get("sx", 1)) for t in T]}


def mill(yaw):
    """The mill of Millbrook with its sails as they stand there, turned."""
    T = layout("millbrook")["things"]; a = next(t for t in T if t["m"].endswith("/windmill")); b = min((t for t in T if t["m"].endswith("windmill_sails")), key=lambda t: math.hypot(t["x"] - a["x"], t["z"] - a["z"]))
    d = yaw - a.get("yaw", 0); dx, dz = b["x"] - a["x"], b["z"] - a["z"]; c, s = math.cos(d), math.sin(d); up = b["Y"] - a["Y"] if "Y" in a and "Y" in b else float(b.get("Y", b.get("y", 0))) - (float(a.get("Y", 0)) if "Y" in b else 0)
    return [dict(m=a["m"], yaw=yaw, s=a.get("s", 1)), dict(m=b["m"], x=dx * c + dz * s, z=-dx * s + dz * c, y=up, yaw=b.get("yaw", 0) + d, s=b.get("s", 1))]


if __name__ == "__main__": main()
