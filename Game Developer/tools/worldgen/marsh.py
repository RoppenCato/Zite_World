"""The marsh made a marsh, after everything else has been laid: pools one wades through in its hunting grounds and between them (black water, as the design has it), reeds and lilies at their rims, mushrooms by the ways.
And banks for the few places where a river stood higher than the ground beside it. It touches nothing outside the Mistveil but those banks, so nobody's things shift. bake.py calls it; by itself, on the land that was kept
(`bake.py keep` writes out/L.pkl):      python tools/worldgen/marsh.py [dry]      Owner: Ross."""
import json, os, sys
import numpy as np
from nz import *
from plan import *

WET = dict(leech_shallows=.60, sunken_graves=.46, witchlight_fen=.46, scaleback_huts=.32, bogtroll_mounds=.30); ELSE = .30      # how much of a place lies under water
STANDS = ("willow", "mangrove", "deadtree", "reeds", "cattail", "lily", "tomb", "ruin", "grave", "mound")                     # what may stand in it


def banks(L, say=print):
    """Where the water's face ends over lower ground it was seen as a straight cut: the ground there is raised to it."""
    has = L.face > -900; edge = np.zeros_like(has); rim = np.zeros_like(has); rim[2:-2, 2:-2] = True
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)): edge |= ~np.roll(has, d, (0, 1))
    bad = has & edge & (L.face - L.h > .04) & rim; top = np.where(bad, L.face + .12, -1000).astype(f32)
    for k in range(5):
        p = np.pad(top, 1, constant_values=-1000); top = np.maximum(top, np.maximum.reduce([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]]) - (.03 if k < 1 else .45))
    go = ~L.water | bad; new = np.where(go & (top - L.h < 1.3), np.maximum(L.h, top), L.h); say("  %d places of a river's end banked up, %.2f m at the most" % (int(bad.sum()), float((new - L.h).max()))); L.h = (np.round(new * 128) / 128).astype(f32)


def pools(L, say=print):
    zone = L.zone == ZI["mistveil"]; n = fbm(X, Z, 27, 3, 501, .5) + noise(X, Z, 9, 502) * .10; much = np.full(n.shape, ELSE, f32)
    for id_, m in WET.items(): x, z = spot(id_); r = PLACE[id_]["r"]; k = ss(r + 25, r - 25, np.hypot(X - x, Z - z)); much = much + (m - much) * k
    q = np.linspace(0, 1, 201); v = n - np.interp(1 - much, q, np.quantile(n[zone], q)).astype(f32)                         # over nought: water
    free = ss(6.5, 11, L.dr) * ss(4.0, 7.5, L.dt) * ss(36, 46, L.den) * (1 - np.clip(L.taken.astype(f32) + (L.bare > .3), 0, 1)) * zone * ss(2.6, 1.5, L.h) * ss(18, 30, blur(zone.astype(f32), 8) * 34)
    for h in HUBS: x, z = spot(h); free = free * ss(PLACE[h]["r"] + 6, PLACE[h]["r"] + 16, np.hypot(X - x, Z - z))
    kit = json.load(open(os.path.join(os.path.dirname(LAND), "places", "kit.json"), encoding="utf-8")); kit = kit.get("kit", kit)
    for t in json.load(open(os.path.join(os.path.dirname(LAND), "places", "wild_mistveil.json"), encoding="utf-8"))["things"]:
        b = kit.get(t["m"], {}).get("box"); r = 1.5 + (max(b[1][0] - b[0][0], b[1][2] - b[0][2]) / 2 if b else 1); i, j = int((t["x"] + HALF) / STEP), int((t["z"] + HALF) / STEP); k = int(r / STEP) + 3; s = (slice(max(0, j - k), j + k + 1), slice(max(0, i - k), i + k + 1))
        free[s] = np.minimum(free[s], ss(r, r + 3, np.hypot(X[s] - t["x"], Z[s] - t["z"])))
    for t in L.spots:
        if t["x"] < 400 or t["z"] < 400: continue
        i, j = int((t["x"] + HALF) / STEP), int((t["z"] + HALF) / STEP); s = (slice(max(0, j - 5), j + 6), slice(max(0, i - 5), i + 6)); free[s] = np.minimum(free[s], ss(3, 7, np.hypot(X[s] - t["x"], Z[s] - t["z"])))
    old = L.h; k = ss(0, .035, v) * free; new = np.where(old > 0, old + (np.minimum(old, -.10 - .30 * ss(.02, .16, v)) - old) * k, old); new = (np.round(new * 128) / 128).astype(f32)
    wet = (new < -.02) & zone; near = away(wet, 12) <= 6.01; L.face = np.where(near & zone & (L.face < -900), 0, L.face).astype(f32); L.h = new; L.water = L.face > new
    # what grew there goes along or goes away
    gone = 0
    for id_, (p, kd) in L.plants.items():
        x, z = p[:, 0], p[:, 2]; m = at(L.zone, x, z) == ZI["mistveil"]
        if not m.any(): continue
        d = look(new, x, z) - look(old, x, z); drown = m & (d < -.02) & (at(L.face, x, z) - look(new, x, z) > .05); p = p.copy()
        if "/lily" not in id_: p[:, 1] += np.where(m, d, 0)
        if not any(s in id_.split("/")[-1] for s in STANDS): gone += int(drown.sum()); p = p[~drown]
        L.plants[id_] = (p, kd)
    for id_ in WET: x, z = spot(id_); g = np.hypot(X - x, Z - z) < PLACE[id_]["r"]; say("    %-16s %2.0f %% under water, was %2.0f %%" % (id_, 100 * float((L.face > new)[g].mean()), 100 * float(((L.face > -900) & (old < 0))[g].mean())))
    say("  the marsh's pools; %d plants stood in the way" % gone)


def more(L, f):
    """What stands thicker now, in the form of plants.grow: at the rims of the pools, by the ways, under the willows."""
    from plants import BIG, TREE, BUSH, SMALL
    z = "mistveil"; R = []; put = lambda ids, gap, thick, **k: R.append((z, ids, gap, thick, {**dict(far=SMALL, solid=0, free=.35, slope=.6, size=(.75, 1.35)), **k})); rim = ss(-.35, -.05, L.face - L.h) * ss(.55, .2, L.face - L.h) * (L.face > -900); by = ss(17, 7, np.minimum(L.dt, L.dr - 2)) * ss(3.6, 5, L.dt)
    put(dict(willow_a=1, willow_b=1, willow_c=1), 13, rim * .30 + by * .10, far=BIG, solid=.6, free=2.8, size=(.75, 1.15), wet=1); put(dict(mangrove_a=1, mangrove_b=1), 10, f["wade"] * .10, far=TREE, solid=.45, free=1.9, size=(.7, 1.15), wet=1)
    put(dict(reeds_a=1, reeds_b=1), 2.4, rim * (.16 + .6 * f["patch"]) + by * f["patch2"] * .08, far=150, wet=1); put(dict(cattail_a=1), 2.8, rim * (.06 + .5 * f["patch2"]), far=150, wet=1); put(dict(lily_a=1, lily_b=1), 2.8, f["wade"] * (.05 + .4 * f["patch3"]), water=1, far=110)
    put(dict(fern_a=1), 3.4, f["patch3"] * .16 + by * .12); put(dict(glowmoss_a=1, mushrooms_a=1, mushrooms_b=1), 3.6, by * .20 + f["patch4"] * .07 + f["wood"] * .08, far=110); put(dict(pitcher_a=1), 6, rim * .16 + by * .05, far=BUSH, free=.9)
    return R


def wet(L, say=print):
    import plants, shore
    banks(L, say); pools(L, say); f = plants.fields(L); plants.sow(L, say, more(L, f)); L.face = shore.trim(L.face.astype(f32), L.h, say); L.water = L.face > L.h


if __name__ == "__main__":
    import pickle, time
    import bake, paint
    t0 = time.time(); say = lambda s: print("%6.1f s %s" % (time.time() - t0, s), flush=True); L = pickle.load(open(os.path.join(HERE, "out", "L.pkl"), "rb")); say("the land that was kept"); L.old = L.h.copy(); wet(L, say); paint.paint(L, say)
    d = np.abs(L.h - L.old) > 1e-4; say("%d points of the ground moved, %d of them out of the marsh" % (int(d.sum()), int((d & (L.zone != ZI["mistveil"])).sum())))
    if "dry" not in sys.argv: bake.write(L); say("written into %s" % LAND)
