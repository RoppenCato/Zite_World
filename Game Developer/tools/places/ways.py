"""Along the roads: every bridge of Ross's roads.json, boards at the fords, signposts where roads meet, milestones, shrines, lamps on the last bends before a hub. Owner: Chuck.      python tools/places/ways.py"""
from bits import *
import lay

R = roads(); W = Lay("ways", 0, 0, 1536, seed=41, roads_=False); BY = {r["id"]: r for r in R["roads"]}


def span(L, m, x, z, yaw, s=1., half=None, up=0.):
    """A bridge whose ends lie on the banks, however uneven they are."""
    h = (half or KIT[m]["box"][1][2]) * s; a = rad(yaw); g0, g1 = high(x + math.sin(a) * h, z + math.cos(a) * h), high(x - math.sin(a) * h, z - math.cos(a) * h); L.put(m, x, z, yaw, Y=(g0 + g1) / 2 + up, s=s, lean=round((g0 - g1) / (2 * h), 4))


for b in R["bridges"]:
    if b["kind"] == "city": continue
    x, z, yaw = b["x"], b["z"], b["yaw"]; T = Lay("_" + b["id"], x, z, 34, roads_=False); far = lambda s: (x + math.sin(rad(yaw)) * s, z + math.cos(rad(yaw)) * s); T.home = far(-24)
    if b["kind"] == "gorge": span(T, "town/anvilrest/bridge", x, z, yaw, 1.36, 12.0, .04); [T.put("town/anvilrest/brazier", *polar(*far(s * 18.4), 4.4, q - yaw), 0) for s in (-1, 1) for q in (0, 180)]
    elif b["kind"] == "bridge": span(T, "props/bridge_stone", x, z, yaw, 1.0, 10.2, .03); [T.put("props/lamp_a", *polar(*far(s * 11.6), 3.4, q - yaw), 90 * (1 if q else -1) + yaw) for s in (-1, 1) for q in (0, 180)]
    else: span(T, "props/footbridge" if b["half"] < 3 else "props/bridge_wood", x, z, yaw, 1.0, None, .03)
    e = far(24); T.goals.append((e[0], e[1], high(*e), "the other side")); T.goals.append((x, z, T.base(T.things[0]) + (0 if b["kind"] == "gorge" else .7), "the deck")); ok = T.check(); print(b["id"], b["kind"], "ends on the ground" if ok else T.notes, "deck %.1f" % T.base(T.things[0])); T.picture(6); W.things += T.things; W.occ += T.occ

for r in R["roads"]: W.way([(p[0], p[2]) for p in r["pts"]], r["wide"] * .62)
HUBS = {k: v[1:] for k, v in NAMES.items()}; far_from_hubs = lambda x, z, d: all(math.hypot(x - a, z - b) > (d if k != "aurenhal" else 300) for k, (a, b) in HUBS.items())
LAIR = {}; import lairs; TR = {v: k for k, v in lairs.TRAIL.items()}
AREA = {}
import re
for m in re.finditer(r"`(\w+)` ([^|`]+?) \| (-?\d+), (-?\d+) \|", open(os.path.join(HERE, "..", "..", "docs", "design.md"), encoding="utf-8").read()): AREA[m[1]] = (m[2].strip(), int(m[3]), int(m[4]))
for a in json.load(open(os.path.join(HERE, "..", "..", "game", "data", "zones.json"), encoding="utf-8"))["areas"]: AREA.setdefault(a["id"], (a["name"], a["x"], a["z"]))      # what came after the design: the Dawn Stair


def beside(x, z, a, side, off): return x + math.cos(rad(a)) * off * side, z - math.sin(rad(a)) * off * side


# where a trail leaves a road: a post that names where it goes, and where the road goes both ways
posts = []
for r in R["roads"]:
    if r["kind"] != "trail": continue
    for end, nxt in ((r["pts"][0], r["pts"][min(4, len(r["pts"]) - 1)]), (r["pts"][-1], r["pts"][max(-5, -len(r["pts"]))])):
        x, z = end[0], end[2]
        near = [q for q in R["roads"] if q["kind"] == "road" and min(math.hypot(p[0] - x, p[2] - z) for p in q["pts"]) < 9]
        if not near or not far_from_hubs(x, z, 75) or any(math.hypot(x - a, z - b) < 45 for a, b in posts): continue
        other = r["pts"][-1] if end is r["pts"][0] else r["pts"][0]; goal = min(AREA.values(), key=lambda q: math.hypot(q[1] - other[0], q[2] - other[2])); d = math.atan2(nxt[0] - x, nxt[2] - z)
        for turn in (.6, -.6, 1.1, -1.1):
            px, pz = x + math.sin(d + turn) * 5.4, z + math.cos(d + turn) * 5.4
            if not W.near(px, pz, .5) and not wet(px, pz): break
        else: continue
        a, b = near[0]["id"].split("-") if "-" in near[0]["id"] else (None, None); signpost(W, px, pz, [(goal[0], nxt[0], nxt[2])] + [(NAMES[h][0], *min(((p[0], p[2]) for p in near[0]["pts"] if 14 < math.hypot(p[0] - x, p[2] - z) < 40), key=lambda p: math.hypot(p[0] - NAMES[h][1], p[1] - NAMES[h][2]), default=NAMES[h][1:])) for h in (a, b) if h in NAMES]); posts.append((x, z))
print("signposts:", len(posts))
# milestones and lamps along the great roads, a shrine now and then, each on the side where there is room
shrines = 0; last = []
for r in R["roads"]:
    if r["kind"] != "road": continue
    P = [(p[0], p[2]) for p in r["pts"]]
    for k, (x, z, a) in enumerate(along(P, 62, 0, 40)):
        if not far_from_hubs(x, z, 92) or wet(x, z): continue
        side = 1 if k % 2 else -1; m = "props/milestone" if k % 3 else "props/lamp_a"
        if k % 7 == 3 and all(math.hypot(x - q[0], z - q[1]) > 260 for q in last):
            X, Z = beside(x, z, a, side, 7.0); X2, Z2 = beside(x, z, a, side, 5.4)
            if not W.near(X, Z, 1.6) and not wet(X, Z) and abs(high(X, Z) - high(x, z)) < 1.4:
                W.put("props/shrine", X, Z, look(X, Z, x, z), s=1.15); W.put("props/bench_a", *beside(x + math.sin(rad(a)) * 3.4, z + math.cos(rad(a)) * 3.4, a, side, 6.4), look(X, Z, x, z)); W.put("nature/crownlands/flowerbed_a", *beside(x - math.sin(rad(a)) * 2.2, z - math.cos(rad(a)) * 2.2, a, side, 6.4), 0); shrines += 1; last.append((x, z)); continue
        X, Z = beside(x, z, a, side, 3.7)
        if not W.near(X, Z, .3) and not wet(X, Z) and abs(high(X, Z) - high(x, z)) < 1.2: W.put(m, X, Z, look(X, Z, x, z))
print("shrines:", shrines); W.done(check=False, picture=False)
