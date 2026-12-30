"""Who sees somebody goes straight to him: where does he stick?      python tools/places/straight.py millbrook [x,z ...]      Owner: Chuck.
From the waystone, from the square (24 places round its middle) and from every person of a hub to every other within 75 m, and to the places given besides (a task outside: from everybody), sliding along what stands there, as his feet do. A line for each place where he comes no further: how many of the ways, on what, an example."""
import collections, json, math, os, sys
from lay import KIT, GAME, Lay, high, trunks

BODY, STEP, TALL = .32, .35, 1.9


def solids(ids, cx, cz, r):
    out = []
    for f in ids:
        T = json.load(open(os.path.join(GAME, "world", "places", f)))["things"]; out += Lay.solids(type("o", (), {"things": [t for t in T if math.hypot(t["x"] - cx, t["z"] - cz) < r], "base": lambda o, t: Lay.base(o, t)})())
    return out + trunks(cx, cz, r)


def walk(a, b, near, reach=1.6):
    x, z = a; hist = [math.dist(a, b)]; last = None
    for k in range(4000):
        d = math.hypot(b[0] - x, b[1] - z)
        if d < reach: return None
        x += (b[0] - x) / d * .08; z += (b[1] - z) / d * .08; y = high(x, z)
        for _ in range(4):
            hit = False
            for q in near(x, z):
                if q[7] < y + STEP or q[6] > y + TALL: continue
                if q[0] == "r":
                    dx, dz = x - q[1], z - q[2]; m = math.hypot(dx, dz) or 1e-6; o = q[4] + BODY - m
                    if o > 1e-4: x += dx / m * o; z += dz / m * o; hit = True; last = q[8]
                else:
                    c, s = math.cos(q[3]), math.sin(q[3]); dx, dz = x - q[1], z - q[2]; u, v = dx * c - dz * s, dx * s + dz * c; pu, pv = max(-q[4], min(q[4], u)), max(-q[5], min(q[5], v)); m = math.hypot(u - pu, v - pv)
                    if m > BODY - 1e-4: continue
                    if m > 1e-6: nu, nv = u + (u - pu) / m * (BODY - m), v + (v - pv) / m * (BODY - m)
                    elif q[4] - abs(u) < q[5] - abs(v): nu, nv = math.copysign(q[4] + BODY, u), v
                    else: nu, nv = u, math.copysign(q[5] + BODY, v)
                    x, z = q[1] + nu * c + nv * s, q[2] - nu * s + nv * c; hit = True; last = q[8]
            if not hit: break
        hist.append(math.hypot(b[0] - x, b[1] - z))
        if len(hist) > 26 and hist[-26] - hist[-1] < .25: return (x, z, last)
    return (x, z, last)


def main():
    hub = sys.argv[1]; extra = [tuple(float(v) for v in q.split(",")) for q in sys.argv[2:]]; d = json.load(open(os.path.join(GAME, "world", "places", hub + ".json"))); cx, cz = d["x"], d["z"]
    N = json.load(open(os.path.join(GAME, "data", "npcs.json"), encoding="utf-8")); P = []
    def dig(v):
        if isinstance(v, dict):
            if v.get("hub") == hub and "name" in v and "x" in v: q = d["spots"].get(v.get("spot"), v); P.append((v["name"], q["x"], q["z"]))
            else: [dig(q) for q in v.values()]
        elif isinstance(v, list): [dig(q) for q in v]
    dig(N); sp = d["spots"]["waystone"]; P.append(("the waystone", sp["x"], sp["z"])); Q = P + [("the square", cx + r * math.cos(a * .524), cz + r * math.sin(a * .524)) for r in (8, 15) for a in range(12)]
    R = d["r"] + 60; files = [f for f in os.listdir(os.path.join(GAME, "world", "places")) if f.endswith(".json") and f not in ("kit.json", "cut.json") and (f == hub + ".json" or f.startswith("wild_"))]; S = solids(files, cx, cz, R); G = collections.defaultdict(list)
    for q in S:
        r = (max(q[4], q[5]) if q[0] == "r" else math.hypot(q[4], q[5])) + BODY
        for i in range(int((q[1] - r) // 4), int((q[1] + r) // 4) + 1):
            for j in range(int((q[2] - r) // 4), int((q[2] + r) // 4) + 1): G[(i, j)].append(q)
    near = lambda x, z: G.get((int(x // 4), int(z // 4)), ()); at = []; n = 0
    for a in Q:
        for b in [q for q in P if q is not a and math.hypot(a[1] - q[1], a[2] - q[2]) < 75] + [("%g, %g" % e, *e) for e in extra]:
            n += 1; w = walk(a[1:], b[1:], near, 3.2)
            if w and (math.hypot(w[0] - cx, w[1] - cz) < R - 6): at.append((w, a, b))
    seen = []
    for w, a, b in at:
        for s in seen:
            if math.hypot(s[0][0][0] - w[0], s[0][0][1] - w[1]) < 2.2 and s[0][0][2] == w[2]: s.append((w, a, b)); break
        else: seen.append([(w, a, b)])
    print("%s: %d people, %d straight ways, %d stick, at %d places" % (hub, len(P) - 1, n, len(at), len(seen)))
    for s in sorted(seen, key=len, reverse=True): print("   %2d at %6.1f, %6.1f  %-34s %s" % (len(s), s[0][0][0], s[0][0][1], s[0][0][2], "; ".join("%s to %s" % (q[1][0], q[2][0]) for q in s[:4])))


if __name__ == "__main__": main()
