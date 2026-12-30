"""maps.json: which piece of the land each painted map shows, and the outline of every zone. The painting itself: maps.py. Owner: Ross.
python tools/worldgen/sheets.py          writes game/world/land/maps/maps.json from zone.png and zones.json; run it when a border moves, then maps.py
All in world metres, x east, z south.   u = (x - x0) / (x1 - x0), v = (z - z0) / (z1 - z0)"""
import json, os
import numpy as np
from PIL import Image
from nz import *
from plan import DATA, LAND, ZONES, HUBS, LAIRS, AREAS

W, H = 2048, 1365
TO = os.path.join(LAND, "maps")
BOX = dict(world=(-2430, -1650, 2430, 1590), sunblossom=(-903, 426, 837, 1586), moonwhisper=(-1953, 278, -3, 1578), dragonspine=(-1894, -638, -64, 582), crownlands=(-971, -601, 949, 679), goldsands=(-31, -678, 1919, 622),      # Vera's: 3 : 2,
           mistveil=(103, 382, 1903, 1582), frostfang=(-1862, -1580, -62, -380), stormcoast=(60, -1586, 1890, -366), evernight=(-953, -1581, 787, -421), aurenhal=(-360, -240, 360, 240))                                           # each zone nine tenths of the height


def ring(mask):
    """The longest line round a mask on the 2 m grid, as points in metres, softly cut."""
    a = np.pad(blur(mask.astype(f32), 7), 1); m = a > .5; step = {}
    for j, i in np.argwhere(m[:-1, :] != m[1:, :]):  step.setdefault((i, j + 1) if m[j, i] else (i + 1, j + 1), []).append((i + 1, j + 1) if m[j, i] else (i, j + 1))      # the inside always on the same hand
    for j, i in np.argwhere(m[:, :-1] != m[:, 1:]):  step.setdefault((i + 1, j + 1) if m[j, i] else (i + 1, j), []).append((i + 1, j) if m[j, i] else (i + 1, j + 1))
    best = []
    while step:
        # one line after the other, till it comes home
        a0 = next(iter(step)); p = a0; line = []
        for turn in range(10 ** 6):
            line.append(p); n = step.get(p)
            if not n: break
            q = n.pop()
            if not n: del step[p]
            p = q
            if p == a0: break
        if len(line) > len(best): best = line
    if not best: raise SystemExit("no outline")
    q = np.array(best, float); return np.stack([(q[:, 0] - 1.5) * STEP - HALF, (q[:, 1] - 1.5) * STEP - HALF], 1)


def fewer(p, most):
    """The same ring with at most so many points: those stay that make its shape (Douglas and Peucker)."""
    def cut(a, b, e, keep):
        todo = [(a, b)]
        while todo:
            a, b = todo.pop()
            if b - a < 2: continue
            v = p[b] - p[a]; l = np.hypot(*v); d = p[a + 1:b] - p[a]; far = np.abs(d[:, 0] * v[1] - d[:, 1] * v[0]) / l if l > 1e-6 else np.hypot(d[:, 0], d[:, 1])
            k = int(far.argmax())
            if far[k] > e: keep.add(a + 1 + k); todo += [(a, a + 1 + k), (a + 1 + k, b)]
    e = 2.0
    while True:
        far = int(np.hypot(*(p - p[0]).T).argmax()); keep = {0, far, len(p) - 1}; cut(0, far, e, keep); cut(far, len(p) - 1, e, keep)
        if len(keep) <= most: return p[sorted(keep)]
        e *= 1.15


def quiet(mask):
    """Where a name may stand on the great sheet: far from towns, lairs and the border, and near the middle."""
    x, z = X[::8, ::8], Z[::8, ::8]; m = mask[::8, ::8]; off = np.full(x.shape, 1e9)
    for h in HUBS.values(): off = np.minimum(off, np.hypot((x - h["x"]) * .5, z - h["z"] + 20) - h["r"] * .6)
    for a in LAIRS: off = np.minimum(off, np.hypot((x - AREAS[a]["x"]) * .5, z - AREAS[a]["z"]) + 25)
    room = np.minimum(inside(mask)[::8, ::8] * .5, 110); mid = np.hypot(x - x[m].mean(), z - z[m].mean())
    s = np.where(m, np.minimum(off, 130) + room - mid * .22, -1e9); k = np.unravel_index(s.argmax(), s.shape); return float(x[k]), float(z[k])


def inside(mask):
    """Metres to the nearest point that is not in the mask; the world's own edge counts."""
    a = np.pad(mask, 1)[1:-1, 1:-1].copy(); a[0] = a[-1] = False; a[:, 0] = a[:, -1] = False
    return away(~a, 400)


def whole(n, m, places):
    """Says so when something of a zone does not stand on its page."""
    x0, z0, x1, z1 = BOX[n]; r, c = np.where(m); out = float(((AX[c] < x0) | (AX[c] > x1) | (AX[r] < z0) | (AX[r] > z1)).mean())
    lost = [q["id"] for q in places if q["zone"] == n and not (x0 + q["r"] < q["x"] < x1 - q["r"] and z0 + q["r"] < q["z"] < z1 - q["r"])]
    return "%.1f %% of it beyond the page%s" % (out * 100, "; NOT WHOLE: " + ", ".join(lost) if lost else "")


def main():
    zone = np.asarray(Image.open(os.path.join(LAND, "zone.png"))); maps = {}; zones = {}
    for i, n in enumerate(ZONES):
        m = zone == i; r, c = np.where(m); maps[n] = {"file": n + ".webp", "box": BOX[n]}
        o = fewer(ring(m), 140); o = np.clip(o, -HALF, HALF); zones[n] = {"outline": [[round(float(a)), round(float(b))] for a, b in o], "mid": [round(float(c.mean() * STEP - HALF)), round(float(r.mean() * STEP - HALF))], "sign": [0, 440] if n == "crownlands" else [round(q) for q in quiet(m)]}
        print("%-12s %4d m broad, outline %3d points, sign %s, %s" % (n, BOX[n][2] - BOX[n][0], len(o), zones[n]["sign"], whole(n, m, DATA["hubs"] + DATA["areas"])))
    for n in ("aurenhal", "world"): maps[n] = {"file": n + ".webp", "box": BOX[n]}
    os.makedirs(TO, exist_ok=True)
    with open(os.path.join(TO, "maps.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write('{"_": "The painted maps (tools/worldgen/sheets.py, maps.py; Ross). World metres, x east, z south. box: the whole picture, [x0, z0, x1, z1]. outline: a ring round the zone. sign: where its name may stand on the great sheet",\n"size": [%d, %d],\n"maps": {\n' % (W, H))
        f.write(",\n".join('"%s": %s' % (k, json.dumps(v)) for k, v in maps.items())); f.write('},\n"zones": {\n'); f.write(",\n".join('"%s": %s' % (k, json.dumps(v)) for k, v in zones.items())); f.write("}}\n")


if __name__ == "__main__": main()
