"""Which of Ross's plants stand inside something of mine?      python tools/places/overlap.py"""
import json, os, sys, math, collections
import numpy as np
from lay import KIT, GAME, Lay
D = json.load(open(os.path.join(GAME, "world", "land", "plants.json"))); B = np.fromfile(os.path.join(GAME, "world", "land", "plants.bin"), "<f4").reshape(-1, 6); print(len(B), D["count"], D["row"])
kind = [None] * len(B); solid = np.zeros(len(B))
for m, q in D["models"].items():
    for a, n in q["blocks"].values():
        for i in range(a, a + n): kind[i] = m
        solid[a:a + n] = q["solid"]
G = collections.defaultdict(list)
for i, r in enumerate(B): G[(int(r[0] // 8), int(r[2] // 8))].append(i)
out = {}
for f in sorted(os.listdir(os.path.join(GAME, "world", "places"))):
    if not f.endswith(".json") or f in ("kit.json", "cut.json"): continue
    d = json.load(open(os.path.join(GAME, "world", "places", f))); hit = set()
    for t in d["things"]:
        if t.get("y", 0) > 3 or t["m"].startswith("nature/"): continue
        b = KIT[t["m"]]["box"]; s = t.get("s", 1); k = s * t.get("sx", 1); a = t.get("yaw", 0); c, n = math.cos(a), math.sin(a); R = max(abs(b[0][0]), abs(b[1][0]), abs(b[0][2]), abs(b[1][2])) * 1.42 * max(s, k)
        for i in range(int((t["x"] - R) // 8), int((t["x"] + R) // 8) + 1):
            for j in range(int((t["z"] - R) // 8), int((t["z"] + R) // 8) + 1):
                for p in G.get((i, j), ()):
                    dx, dz = B[p][0] - t["x"], B[p][2] - t["z"]; x, z = dx * c - dz * n, dx * n + dz * c; g = .25 + solid[p]
                    if b[0][0] * k - g < x < b[1][0] * k + g and b[0][2] * s - g < z < b[1][2] * s + g: hit.add(p)
    out[f] = hit; print("%-26s %4d plants inside things, %3d of them trunks and rocks   %s" % (f, len(hit), sum(solid[p] > 0 for p in hit), collections.Counter(kind[p].split("/")[-1] for p in hit).most_common(4)))
hide = [i for x, z in ((-1037.8, -300.9), (1256.2, -1365.2)) for i in G[(int(x // 8), int(z // 8))] if solid[i] >= 0 and "pine" in kind[i].split("/")[-1] and math.hypot(B[i][0] - x, B[i][2] - z) < .5]; out["hides"] = set(hide); print(len(hide), "that hide something: a pine straight before the vault's gate, one before the wreck (Percy, AD)")
json.dump({"count": len(B), "rows": sorted(int(p) for h in out.values() for p in h)}, open(os.path.join(GAME, "world", "places", "cut.json"), "w"))      # plants.gd leaves these out (Keith)
