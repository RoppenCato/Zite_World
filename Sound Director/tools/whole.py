"""Is every file of the delivery whole? Opens each one in out/game/sounds: its length against what its render wrote down, its size against the budget, its loudest place, silence.   python tools/whole.py"""
import glob, json, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab import *
from concurrent.futures import ThreadPoolExecutor
G = os.path.join(STUDIO, "out", "game", "sounds"); jobs = []
for p in glob.glob(os.path.join(WORK, "meta", "*.json")):
    m = json.load(open(p, encoding="utf-8")); L = m["secs"] if len(m["secs"]) == len(m["index"]["f"]) else [None] * len(m["index"]["f"]); jobs += [(f, s, m) for f, s in zip(m["index"]["f"], L)]
def one(j):
    f, s, m = j; p = os.path.join(G, f)
    if not os.path.exists(p): return "GONE " + f
    try: x, r = sf.read(p, always_2d=True)
    except Exception as e: return "BROKEN %s %s" % (f, e)
    n = len(x) / r; k = os.path.getsize(p) / 1024; big = 3072 if m.get("music") else 1200 if f.startswith("air_") and m["index"].get("loop") else 60; o = []
    if s and abs(n - s) > .06 + s * .01: o.append("%.2f s, not %.2f" % (n, s))
    if r != 48000: o.append("%d Hz" % r)
    if k > big: o.append("%.0f KB" % k)
    if not len(x) or np.abs(x).max() < .05: o.append("nearly silent")
    elif np.abs(x).max() >= 1.0: o.append("clips %.2f" % np.abs(x).max())
    return "%s: %s" % (f, ", ".join(o)) if o else None
with ThreadPoolExecutor(6) as ex: bad = [q for q in ex.map(one, jobs) if q]
print("%d files read, %d with something" % (len(jobs), len(bad))); print("\n".join(bad[:60]))
