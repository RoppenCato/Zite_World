"""Bakes the whole land into game/world/land/ in one go:   python tools/worldgen/bake.py            (about a minute and a half; the formats: README.md here)
  quick     without rain on the mountains          look      pictures of each zone and from walkers' eyes into tools/worldgen/out/ (not in git)          dry       writes nothing into the game
Ends with 1 when a place cannot be reached, is not level or not dry; says which."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from nz import *
from plan import *
import land, stair, spots, plants, marsh, paint, picture, view

t0 = time.time()
say = lambda s: print("%6.1f s %s" % (time.time() - t0, s), flush=True)
OUT = os.path.join(HERE, "out")


def u8(a): return np.clip(np.rint(np.asarray(a) * 255), 0, 255).astype(np.uint8)


def write(L):
    os.makedirs(LAND, exist_ok=True); p = lambda n: os.path.join(LAND, n); G = L.G
    L.h.astype("<f4").tofile(p("height.bin")); L.face.astype("<f4").tofile(p("water.bin")); plants.write(L, LAND)
    fl = np.clip(L.flow / 4 * 127 + 128, 0, 255).round().astype(np.uint8)
    pics = {
        "ground.png": np.stack([u8(G[k]) for k in ("grass", "path", "rock", "sand")], -1), "ground2.png": np.stack([u8(G[k]) for k in ("snow", "moss", "paving", "special")], -1),
        "tint.png": np.dstack([(L.tint / 2).round().clip(0, 127).astype(np.uint8) * 2, u8(L.thick) & 248]), "grass.png": L.grass & np.array([255, 240, 255, 240], np.uint8), "zone.png": L.zone, "edge.png": np.clip(L.edge, 0, 255).astype(np.uint8), "flow.png": np.dstack([fl, np.zeros((N, N, 1), np.uint8)]),
    }
    many([lambda n=n, a=a: Image.fromarray(a).save(p(n), compress_level=9) for n, a in pics.items()])
    rows_ = []
    for kind, l, w in (("road", L.roads, 4.2), ("trail", L.trails, None)):
        for r in l:
            q = r["p"][::2] if len(r["p"]) % 2 else np.vstack([r["p"][::2], r["p"][-1:]]); y = look(L.h, q[:, 0], q[:, 1]); rows_.append({"id": r["name"], "kind": kind, "wide": r["wide"], "pts": [[round(float(a), 1), round(float(b), 2), round(float(c), 1)] for a, b, c in zip(q[:, 0], y, q[:, 1])]})
    riv = [{"id": r["name"], "pts": [[round(float(a), 1), round(float(f), 2), round(float(b), 1), round(float(w), 1)] for a, b, w, f in r["p"][::3]]} for r in L.rivers]
    br = [{"id": b["id"], "way": b["way"], "x": round(b["x"], 1), "z": round(b["z"], 1), "yaw": round(b["yaw"], 1), "face": round(b["face"], 2), "deck": round(float(L.deck[b["id"]]), 2), "half": round(b["half"], 1), "kind": "gorge" if b["gorge"] else "bridge" if b["road"] else "ford"} for b in L.bridges]
    br += [{"id": i, "way": i, "x": x, "z": z, "yaw": a, "face": LAKE, "deck": 45.0, "half": 40.0, "kind": "city"} for i, x, z, a in CITY_BRIDGES]
    json.dump({"_": "tools/worldgen/README.md", "roads": rows_, "rivers": riv, "bridges": br}, open(p("roads.json"), "w", newline="\n"), separators=(",", ":"))
    open(p("spots.json"), "w", newline="\n").write('{"_":"tools/worldgen/README.md","spots":[\n' + ",\n".join(json.dumps(q, separators=(",", ":")) for q in L.spots) + "\n]}\n")
    picture.draw(L, p("map.png"), say)


def main():
    a = sys.argv[1:]; L = land.build("quick" in a, say); stair.build(L, say); spots.check(L); spots.choose(L); say("  %d spots" % len(L.spots)); plants.sow(L, say)
    L.deck = {b["id"]: max(b["face"] + 1.2, float(max(look(L.h, np.array([b["x"] + np.sin(np.radians(b["yaw"])) * s * (b["half"] + 5)]), np.array([b["z"] + np.cos(np.radians(b["yaw"])) * s * (b["half"] + 5)]))[0] for s in (-1, 1)))) for b in L.bridges}
    if "keep" in a: import pickle; os.makedirs(OUT, exist_ok=True); pickle.dump(L, open(os.path.join(OUT, "L.pkl"), "wb"))       # to look into with python, and for marsh.py by itself
    marsh.wet(L, say); paint.paint(L, say)
    if "dry" not in a: write(L); say("written into %s" % LAND)
    if "look" in a: view.album(L, OUT, say)
    steep = slope(L.h); on = L.reach & ~L.water
    n_ = len(KEPT); say("%d of %d places stand where they stood; sought anew: %s" % (n_ - len(L.moved), n_, ", ".join(L.moved) or "none"))
    say("land %.1f km2, of it %.0f %% on foot, %.0f %% of that steeper than 15 degrees; highest %.0f m" % (float((~L.water).mean()) * 9.44, 100 * float(on.sum() / (~L.water).sum()), 100 * float((steep[on] > np.tan(np.radians(15))).mean()), L.h.max()))
    soft = (~L.water) & (L.mount < 4)
    say("ground out of the mountains steeper than 15 degrees: " + ", ".join("%s %.0f %%" % (z, 100 * float((steep[soft & (L.zone == i)] > np.tan(np.radians(15))).mean())) for i, z in enumerate(ZONES)))
    print("BAKE: %s" % ("no faults" if not L.faults else "%d faults" % len(L.faults))); [print("  !! " + q) for q in L.faults]
    return L


if __name__ == "__main__":
    L = main(); sys.exit(1 if L.faults else 0)
