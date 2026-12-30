"""The first road, Hearthglade to Millbrook (find 14: 107 s of nothing): a cart left standing with its apples and a small chest beside it, what the boar and the wolf quarrel about (they stand in data/spawns.json, quarrel_millbrook),
and a bench with a cat where the valley opens. Owner: Ross.      python tools/worldgen/road.py      then python tools/places/overlap.py
Writes game/world/places/road_millbrook.json and the row of the chest in the land's spots.json; all is told in metres along the road from the camp, so it goes with the road when that moves.
What stood there already: herb 128 m, Nils and his boat 162 to 187, shrine 225, chest and herb 301 and 352 (Dale, npcs.json "wayside")."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__)); GAME = os.path.join(HERE, "..", "..", "game"); LAND = os.path.join(GAME, "world", "land")
CART, VIEW, QUARREL = (107, 5.4), (356, -5.6), (-108.3, 990.2)      # metres along, metres to the right (minus: left)


def road():
    P = [(q[0], q[2]) for q in next(r for r in json.load(open(os.path.join(LAND, "roads.json")))["roads"] if r["id"] == "hearthglade-millbrook")["pts"]]
    def at(s):
        for a, b in zip(P, P[1:]):
            l = math.dist(a, b)
            if s <= l: return a[0] + (b[0] - a[0]) * s / l, a[1] + (b[1] - a[1]) * s / l, math.atan2(b[0] - a[0], b[1] - a[1])
            s -= l
    return at


def beside(s, off):
    """off metres to the right of him who goes to Millbrook, and the way he looks"""
    x, z, y = road()(s); return x - math.cos(y) * off, z + math.sin(y) * off, y


class Set:
    """Things round a place: put(model, right, ahead, turned) as he sees them who stands there and looks along yaw"""
    def __init__(S, x, z, yaw): S.x, S.z, S.yaw, S.things = x, z, yaw, []
    def at(S, r, a): return S.x - math.cos(S.yaw) * r + math.sin(S.yaw) * a, S.z + math.sin(S.yaw) * r + math.cos(S.yaw) * a
    def put(S, m, r, a, turn=0., **more):
        x, z = S.at(r, a); t = {"m": m, "x": round(x, 2), "z": round(z, 2), "yaw": round(math.remainder(S.yaw + math.radians(turn), math.tau), 3)}; t.update(more); S.things.append(t)


cart = Set(*beside(*CART))
def chest():
    """x, z and the way it looks: to the road. spots.py asks for it too, so that a bake keeps it"""
    x, z = cart.at(2.3, -.6); r = beside(CART[0], 0); return round(x, 1), round(z, 1), round(math.atan2(r[0] - x, r[1] - z), 2)


def lay():
    c = cart
    c.put("props/cart_a", 0, 0, 155, lean=-.2, y=-.12)
    c.put("props/fruit_crate_a", -1.2, 1.5, 25); c.put("props/fruit_crate_b", .5, -2.3, -40); c.put("props/sack_a", 1.3, -1.7, 70); c.put("props/barrel_b", 1.5, 1.5, 10); c.put("props/basket_a", -.5, 2.5, 0)
    c.put("props/sign_a", -2.1, -3.0, 180, say="Back by noon")
    v = Set(*beside(*VIEW)); v.yaw = math.radians(84)      # over the fields, to the tower and the mills
    v.put("props/bench_a", 0, 0); v.put("props/cat_a", .42, .02, 25, y=.44); v.put("props/rug_a", -2.5, 1.0, 12); v.put("props/basket_a", -3.2, .8, 40); v.put("props/cat_c", -2.1, 1.1, -60); v.put("props/lamp_a", 1.7, -.5, 0)
    for r, a, m in ((-1.6, -1.3, "nature/sunblossom/flowerbush_a"), (1.0, -1.9, "nature/sunblossom/flowerbush_b"), (3.0, -.4, "nature/crownlands/flowerbed_a"), (-4.7, .4, "nature/crownlands/flowerbed_b"), (-.5, -2.0, "nature/sunblossom/sunflower_a"), (-3.1, -1.5, "nature/sunblossom/sunflower_a"), (2.5, -1.8, "nature/sunblossom/sunflower_a")): v.put(m, r, a, r * 77)
    q = Set(*QUARREL, 0); q.put("props/basket_a", 0, 0, 30)
    return c.things + v.things + q.things


if __name__ == "__main__":
    T = lay(); row = lambda q: json.dumps(q, separators=(",", ":"))
    with open(os.path.join(GAME, "world", "places", "road_millbrook.json"), "w", newline="\n") as o: o.write('{"id":"road_millbrook","x":-80,"z":1080,"r":130,\n"spots":{},\n"things":[\n%s\n]}\n' % ",\n".join(map(row, T)))
    import numpy as np
    from nz import look
    h = np.fromfile(os.path.join(LAND, "height.bin"), "<f4"); n = int(len(h) ** .5); x, z, yaw = chest(); y = float(look(h.reshape(n, n), np.array([x]), np.array([z]))[0])
    f = os.path.join(LAND, "spots.json"); L = [l for l in open(f, encoding="utf-8").read().split("\n") if '"chest_sunblossom_7"' not in l]; i = L.index("]}"); L[i - 1] = L[i - 1].rstrip(",") + ","
    L.insert(i, row({"id": "chest_sunblossom_7", "kind": "chest", "x": x, "y": round(y, 2), "z": z, "yaw": yaw, "r": 1.5, "zone": "sunblossom"})); open(f, "w", encoding="utf-8", newline="\n").write("\n".join(L)); print(len(T), "things;", L[i])
