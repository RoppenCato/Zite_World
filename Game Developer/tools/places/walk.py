"""Walks every way of Ross's from end to end through all that stands, in half metres, and says where he is stopped.      python tools/places/walk.py"""
import json, os, sys, math, collections
from lay import *

G = collections.defaultdict(list); n = 0
for f in sorted(os.listdir(os.path.join(GAME, "world", "places"))):
    if not f.endswith(".json") or f in ("kit.json", "cut.json"): continue
    d = json.load(open(os.path.join(GAME, "world", "places", f))); L = Lay("_w", d["x"], d["z"], d["r"], roads_=False); L.things = d["things"]
    for q in L.solids():
        n += 1
        if q[0] == "r": R = q[3]
        else: R = math.hypot(q[4], q[5])
        q = (*q, f)
        for i in range(int((q[1] - R - .4) // 4), int((q[1] + R + .4) // 4) + 1):
            for j in range(int((q[2] - R - .4) // 4), int((q[2] + R + .4) // 4) + 1): G[(i, j)].append(q)


def floors(x, z):
    """[(bottom, top, what)] of what stands at the place"""
    out = []
    for q in G.get((int(x // 4), int(z // 4)), ()):
        dx, dz = x - q[1], z - q[2]
        if q[0] == "r":
            if math.hypot(dx, dz) < q[3] + .3: out.append((q[4], q[5], q[-2], q[-1]))
        else:
            c, s = math.cos(q[3]), math.sin(q[3]); u, v = dx * c - dz * s, dx * s + dz * c
            if abs(u) < q[4] + .3 and abs(v) < q[5] + .3:
                top = q[7]
                if q[0] == "s": top = q[6] + (q[7] - q[6]) * min(1, max(0, (q[5] - v) / (2 * q[5]))); out.append((min(q[6], q[7]) - .4, top, q[-2], q[-1]))
                else: out.append((q[6], top, q[-2], q[-1]))
    return out


def step(y, x, z):
    """Where his feet are next, or what stops him"""
    g = high(x, z); F = floors(x, z); y1 = g
    for b, t, m, f in F:
        if y1 < t <= y + .37: y1 = t
    for b, t, m, f in F:
        if t > y1 + .05 and b < y1 + 1.7: return None, (m, f)
    return y1, None


bad = collections.OrderedDict()
for w in roads()["roads"]:
    P = [(p[0], p[2]) for p in w["pts"]]; y = max([high(*P[0])] + [t for b, t, m, f in floors(*P[0]) if t < high(*P[0]) + 14 and "bridge" in m])
    for a, b in zip(P, P[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1]); u = ((b[0] - a[0]) / max(d, 1e-6), (b[1] - a[1]) / max(d, 1e-6))
        for k in range(int(d / .5) + 1):
            x, z = a[0] + u[0] * k * .5, a[1] + u[1] * k * .5; go = []
            for o in (0, .5, -.5, 1, -1, 1.5, -1.5, 2, -2, 2.6, -2.6, 3.3, -3.3, 4, -4):      # he may go round it
                r, why = step(y, x - u[1] * o, z + u[0] * o)
                if r is not None and r - y < 1.0: go = [r]; break
            if go: y = go[0]
            else: bad.setdefault((w["id"], *(why or ("a step up", ""))), []).append((round(x), round(z))); y = high(x, z)
print("%d solids; ways: %d, stopped on %d" % (n, len(roads()["roads"]), len({k[0] for k in bad})))
for k, v in bad.items(): print("  %-24s %-34s %-22s %d times, first at %s" % (*k, len(v), v[0]))
