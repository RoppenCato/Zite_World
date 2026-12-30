"""Percy, AD's models against the sizes everything was laid out with (kit.json).      python tools/places/compare.py [folder of glb files: else game/models]"""
import json, os, struct, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); GAME = os.path.normpath(os.path.join(HERE, "..", "..", "game")); K = json.load(open(GAME + "/world/places/kit.json")); R = sys.argv[1] if len(sys.argv) > 1 else GAME + "/models"


def quat(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def look(f):
    b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); lo, hi, tri, names = np.full(3, 1e9), np.full(3, -1e9), 0, []
    def go(i, T):
        nonlocal lo, hi, tri
        q = j["nodes"][i]; M = np.eye(4)
        if "matrix" in q: M = np.array(q["matrix"], float).reshape(4, 4).T
        else: M[:3, :3] = quat(q.get("rotation", [0, 0, 0, 1])) * np.array(q.get("scale", [1, 1, 1])); M[:3, 3] = q.get("translation", [0, 0, 0])
        T = T @ M
        if "mesh" in q:
            names.append(q.get("name", "?"))
            for p in j["meshes"][q["mesh"]]["primitives"]:
                a = j["accessors"][p["attributes"]["POSITION"]]; tri += j["accessors"][p["indices"]]["count"] // 3 if "indices" in p else a["count"] // 3
                for c in range(8): v = (T @ np.array([*(a["max" if c >> k & 1 else "min"][k] for k in range(3)), 1]))[:3]; lo = np.minimum(lo, v); hi = np.maximum(hi, v)
        for c in q.get("children", []): go(c, T)
    for i in j["scenes"][j.get("scene", 0)]["nodes"]: go(i, np.eye(4))
    return lo, hi, tri, names


if __name__ == "__main__":
    seen = 0
    for k, v in K.items():
        f = "%s/%s.glb" % (R, k)
        if not os.path.exists(f): continue
        seen += 1; lo, hi, tri, names = look(f); b = np.array(v["box"]); d = np.concatenate([lo - b[0], hi - b[1]]); w = b[1] - b[0]
        if max(abs(d[[0, 2, 3, 4, 5]])) > .12 * max(w) + .25 or len(names) > 1: print("%-34s mine %s..%s  his %s..%s  %5d tri %s" % (k, b[0].round(1), b[1].round(1), lo.round(1), hi.round(1), tri, names if len(names) > 1 else ""))
    print(seen, "of", len(K), "have come")
