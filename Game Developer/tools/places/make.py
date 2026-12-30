"""Writes the stand-ins and kit.json: read standins.py. Owner: Chuck."""
import json, math, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from wilds import KIT, OUT, M


def one(i):
    fn, far = KIT[i]; m = M()
    try: fn(m, i)
    except Exception as e: import traceback; return i, None, traceback.format_exc(limit=-2)
    m.paint(); lo, hi = m.bounds(); m.save(os.path.join(OUT, "standin", i + ".glb")); w = max(hi[0] - lo[0], hi[1], hi[2] - lo[2])
    r = lambda v: [round(float(x), 2) if not isinstance(x, str) else x for x in v]
    return i, {"box": [r(lo), r(hi)], "far": far or int(min(6000, max(70, 45 * w))), "tris": int(m.tris()), "solids": [r(s) for s in m.solids]}, ""


if __name__ == "__main__":
    t = time.time(); words = sys.argv[1:]; ids = [i for i in KIT if not words or any(w in i for w in words)]; f = os.path.join(OUT, "kit.json"); kit = {}
    if words and os.path.exists(f): kit = json.load(open(f))
    bad = 0; tris = 0
    with ProcessPoolExecutor(8) as ex:
        for i, d, err in ex.map(one, ids, chunksize=4):
            if err: print("FAULT", i, err); bad += 1
            else: kit[i] = d; tris += d["tris"]
    os.makedirs(OUT, exist_ok=True)
    with open(f, "w", newline="\n") as o: o.write("{\n" + ",\n".join('"%s": %s' % (i, json.dumps(kit[i], separators=(",", ":"))) for i in sorted(kit)) + "\n}\n")
    print("%d stand-ins, %d faults, %d triangles together, %.1f s" % (len(ids) - bad, bad, tris, time.time() - t))
