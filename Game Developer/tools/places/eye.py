"""What hangs or stands before the eye? It follows him 9 m behind and 3.8 m over his feet: along every written way of a hub (ways/<hub>.json), along the roads into it, and where he stands before somebody. Owner: Chuck.
    python tools/places/eye.py [hubs]      after the layouts      Walls and houses do not count: the eye keeps clear of them by itself (view.gd); told is what it would go through or have right before it."""
from lay import *

HUBS = "hearthglade millbrook lanternroot anvilrest aurenhal saffra stiltmere emberhall gullsrest lastlight".split()
BACK, UP, NEAR = 9.0, 2.2, .45      # the eye's place behind his neck (1.6 m; view.gd: pitch .24); how near a thing may come to the line
THIN = ("lamp", "banner", "bunting", "lantern", "sign", "laundry", "arm", "chime", "awning", "tree", "blossom", "cypress", "plane", "fir", "palm", "pine", "string", "flag", "pennant", "watchtower", "crane", "target", "crystal", "statue", "totem", "tent", "gate", "arch", "pergola", "bower", "candle", "stall")
SELF = ("floating", "island", "cloud", "gull", "platform", "rope_bridge", "wall", "terrace", "plaza", "deck", "walk")


def boxes(things):
    for t in things:
        m = t["m"]
        if not any(w in m.split("/")[-1] for w in THIN) or any(w in m for w in SELF): continue
        k = KIT[m]; b = (k.get("his") or {}).get("box") or k["box"]; s = t.get("s", 1); a = t.get("yaw", 0); y = t["Y"] if "Y" in t else high(t["x"], t["z"]) + t.get("y", 0); P = [(b[0][0] * s * t.get("sx", 1), b[1][0] * s * t.get("sx", 1)), (y + b[0][1] * s, y + b[1][1] * s), (b[0][2] * s, b[1][2] * s)]
        if any(w in m for w in ("tree", "blossom", "cypress", "plane", "fir", "palm", "pine", "totem")):      # a crown is round, not a box
            P[0] = tuple(v * .8 for v in P[0]); P[2] = tuple(v * .8 for v in P[2])
        yield t, math.cos(a), math.sin(a), P, max(abs(v) for v in (*P[0], *P[2])) * 1.42


def meets(B, x, y, z, dx, dz):
    """Which of them come within NEAR of the first 5 m before the eye at x, y, z, that looks along dx, dz and 0.3 down?"""
    for t, c, s, P, r in B:
        if math.hypot(t["x"] - x, t["z"] - z) > r + 6: continue
        for k in range(11):
            q = k * .5; X, Y, Z = x + dx * q - t["x"], y - q * UP / BACK, z + dz * q - t["z"]; u, v = X * c - Z * s, X * s + Z * c
            if P[0][0] - NEAR < u < P[0][1] + NEAR and P[2][0] - NEAR < v < P[2][1] + NEAR and P[1][0] - NEAR < Y < P[1][1] + NEAR: yield t; break


def look_at(hub):
    d = json.load(open(GAME + "/world/places/%s.json" % hub)); W = json.load(open(HERE + "/ways/%s.json" % hub))["ways"]; B = list(boxes(d["things"])); ways = {}; folk = {}; done = set()
    for w in W.values():
        if not w or len(w) < 6: continue
        for a, p in zip([w[0]] * 4 + w, w):
            l = math.hypot(p[0] - a[0], p[1] - a[1]); c = (round(p[0] / 1.5), round(p[1] / 1.5))
            if l < 1 or c in done: continue
            done.add(c); dx, dz = (p[0] - a[0]) / l, (p[1] - a[1]) / l
            for t in meets(B, p[0] - dx * BACK, p[2] + 1.6 + UP, p[1] - dz * BACK, dx, dz): ways.setdefault((t["m"], t["x"], t["z"]), []).append((p[0], p[1]))
    for r in roads()["roads"]:      # and by Ross's roads, from 90 m out
        P = [q for q in r["points"]] if "points" in r else r["pts"]
        for Q in (P, P[::-1]):
            Q = [q for q in Q if math.hypot(q[0] - d["x"], q[-1] - d["z"]) < d["r"] + 90]
            for a, b in zip(Q, Q[1:]):
                l = math.hypot(b[0] - a[0], b[-1] - a[-1])
                if l < .3 or math.hypot(b[0] - d["x"], b[-1] - d["z"]) > math.hypot(a[0] - d["x"], a[-1] - d["z"]) + .2: continue
                dx, dz = (b[0] - a[0]) / l, (b[-1] - a[-1]) / l
                for k in range(max(1, int(l / 1.5))):
                    x, z = a[0] + dx * k * 1.5, a[-1] + dz * k * 1.5
                    for t in meets(B, x - dx * BACK, high(x, z) + 1.6 + UP, z - dz * BACK, dx, dz): ways.setdefault((t["m"], t["x"], t["z"]), []).append((x, z))
    for n, s in d["spots"].items():
        if n == "waystone": continue
        a = s["yaw"]; sx, sz = math.sin(a), math.cos(a); y = s.get("y", high(s["x"], s["z"])); hit = [t for t in meets(B, s["x"] + sx * (BACK + 2.2), y + 1.6 + UP, s["z"] + sz * (BACK + 2.2), -sx, -sz)]
        for t in hit: folk.setdefault(n, []).append("%s %g, %g" % (t["m"], t["x"], t["z"]))
    many = sorted(ways.items(), key=lambda q: -len(q[1])); print("%s: %d things before the eye on its ways, %d of %d people with one before it" % (hub, len(many), len(folk), len(d["spots"])))
    for (m, x, z), P in many[:14]: print("   %-34s %7g %7g   %3d places, as at %g, %g" % (m, x, z, len(P), *P[len(P) // 2]))
    for n, l in folk.items(): print("   before %s: %s" % (n, "; ".join(l)))
    return len(many), len(folk)


if __name__ == "__main__":
    for h in sys.argv[1:] or HUBS: look_at(h)
